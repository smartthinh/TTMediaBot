from __future__ import annotations

import logging
import re
import time
from threading import Thread
from typing import Any, Dict, List, TYPE_CHECKING, Tuple

from bot import app_vars, errors
from bot.TeamTalk.structs import Message, User, UserType, UserStatusMode, UserState
from bot.commands import admin_commands, user_commands
from bot.commands.task_processor import TaskProcessor

re_command = re.compile("[a-z]+")
re_arg_split = re.compile(r"(?<!\\)\|")

if TYPE_CHECKING:
    from bot import Bot


class CommandProcessor:
    def __init__(self, bot: Bot):
        self.task_processor = TaskProcessor(self)
        self.bot = bot
        self.config = bot.config
        self.config_manager = bot.config_manager
        self.cache = bot.cache
        self.cache_manager = bot.cache_manager
        self.module_manager = bot.module_manager
        self.player = bot.player
        self.service_manager = bot.service_manager
        self.ttclient = bot.ttclient
        self.translator = bot.translator
        self.locked = False
        self.current_command_id = 0
        self.pending_playlist_download = {}
        self.pending_ads_option = {}
        self.download_links = {}
        self.adsc_enabled = False
        # Volatile search results state (reset on restart)
        self.search_results_count: int = 1
        self.pending_search_results: Dict[int, List] = {}
        self.commands_dict = {
            "h": user_commands.HelpCommand,
            "adh": admin_commands.AdminHelpCommand,
            "a": user_commands.AboutCommand,
            "p": user_commands.PlayPauseCommand,
            "sv": user_commands.ServiceCommand,
            "s": user_commands.StopCommand,
            "b": user_commands.PreviousTrackCommand,
            "n": user_commands.NextTrackCommand,
            "c": user_commands.SelectTrackCommand,
            "sb": user_commands.SeekBackCommand,
            "sf": user_commands.SeekForwardCommand,
            "v": user_commands.VolumeCommand,
            "sp": user_commands.SpeedCommand,
            "pt": user_commands.PitchCommand,
            "f": user_commands.FavoritesCommand,
            "m": user_commands.ModeCommand,
            "ts": user_commands.TrimSilenceCommand,
            "gl": user_commands.GetLinkCommand,
            "yl": user_commands.YouTubeLinkCommand,
            "ws": user_commands.WhatSongCommand,
            "ly": user_commands.LyricsCommand,
            "sub": user_commands.SubtitleCommand,
            "dl": user_commands.DownloadCommand,
            "dlv": user_commands.DownloadVideoCommand,
            "dlp": user_commands.DownloadPlaylistCommand,
            "r": user_commands.RecentsCommand,
            "jc": user_commands.JoinChannelCommand,
            # --- Fila de reprodução ---
            "qa": user_commands.QueueAddCommand,
            "ql": user_commands.QueueListCommand,
            "qr": user_commands.QueueRemoveCommand,
            "qc": user_commands.QueueClearCommand,
            "qs": user_commands.QueueSkipCommand,
            # --- Modo de resultados de busca ---
            "sr": user_commands.SearchResultsCommand,
            "sl": user_commands.SelectSearchResultCommand,
            "slc": user_commands.SearchResultsCountCommand,
            # --- Download por link ---
            "aad": user_commands.AddLinkCommand,
            "ad": user_commands.AddMultipleLinksCommand,
            "ads": user_commands.DownloadListCommand,
            "ld": user_commands.ListLinksCommand,
            "rd": user_commands.RemoveLinkCommand,
            "ldd": user_commands.DownloadDirectCommand,
            "adsc": user_commands.ToggleLocalDownloadCommand,
            "ra": user_commands.RadioCommand,
            "raf": user_commands.RadioAddFavoriteCommand,
            "rmr": user_commands.RadioRemoveFavoriteCommand,
            "rpf": user_commands.RadioPlayFavoriteCommand,
            "tr": user_commands.ChannelTranslateCommand,
            "tm": user_commands.TimerCommand,
        }
        self.admin_commands_dict = {
            "adh": admin_commands.AdminHelpCommand,
            "cg": admin_commands.ChangeGenderCommand,
            "cl": admin_commands.ChangeLanguageCommand,
            "cn": admin_commands.ChangeNicknameCommand,
            "cs": admin_commands.ChangeStatusCommand,
            "cc": admin_commands.ClearCacheCommand,
            "cm": admin_commands.ChannelMessagesCommand,
            "ajc": admin_commands.JoinChannelCommand,
            "bc": admin_commands.BlockCommandCommand,
            # "ts": TaskSchedulerCommand,
            "l": admin_commands.LockCommand,
            "ua": admin_commands.AdminUsersCommand,
            "ub": admin_commands.BannedUsersCommand,
            "eh": admin_commands.EventHandlingCommand,
            "sc": admin_commands.SaveConfigCommand,
            "va": admin_commands.VoiceTransmissionCommand,
            "rs": admin_commands.RestartCommand,
            "q": admin_commands.QuitCommand,
            "gcid": admin_commands.GetChannelIDCommand,
            "da": admin_commands.DownloadLocalAudioCommand,
            "dv": admin_commands.DownloadLocalVideoCommand,
            "uf": admin_commands.UploadFileCommand,
            "df": admin_commands.DeleteFilesCommand,
        }

    def run(self):
        self.task_processor.start()

    def __call__(self, message: Message) -> None:
        command_thread = Thread(target=self._run, args=(message,))
        command_thread.start()

    def execute_operator_command(
        self, text: str, callback: Optional[Any] = None
    ) -> None:
        """Executes a command issued by the local bot operator (GUI) in a background thread."""
        def _exec():
            channel = getattr(self.ttclient, "channel", None)
            operator_user = User(
                id=-1,
                nickname="Operator",
                username="admin",
                channel=channel,
                type=UserType.Admin,
                is_admin=True,
                status="",
                gender=UserStatusMode.N,
                state=UserState.Null,
                client_name="OperatorGUI",
                version=0,
                user_account=None,
                is_banned=False,
            )
            result_text = ""
            command_name = ""
            try:
                if operator_user.id in self.pending_playlist_download:
                    command_name = "dlp"
                    arg = text
                    del self.pending_playlist_download[operator_user.id]
                elif operator_user.id in self.pending_ads_option:
                    command_name = "ads"
                    arg = text
                    del self.pending_ads_option[operator_user.id]
                else:
                    command_name, arg = self.parse_command(text)

                logging.info(f"Operator executing command '{command_name}' with args '{arg}'")
                if self.check_access(operator_user, command_name):
                    command_class = self.get_command(command_name, operator_user)
                    command = command_class(self)
                    self.current_command_id = id(command)
                    result = command(arg, operator_user)
                    if result:
                        result_text = str(result)
            except errors.InvalidArgumentError:
                result_text = self.help(command_name, operator_user)
            except errors.AccessDeniedError as e:
                result_text = str(e)
            except (errors.ParseCommandError, errors.UnknownCommandError):
                result_text = self.translator.translate('Unknown command. Send "/h" for help.')
            except Exception as e:
                logging.error(f"Error executing operator command '{text}': {e}", exc_info=True)
                result_text = self.translator.translate("Error: {}").format(str(e))

            if callback and result_text:
                try:
                    callback(result_text)
                except Exception as ex:
                    logging.error(f"Error in operator command callback: {ex}")

        Thread(target=_exec, daemon=True).start()

    def _run(self, message: Message) -> None:
        text = (message.text or "").strip()
        is_pending = (
            message.user.id in self.pending_playlist_download
            or message.user.id in self.pending_ads_option
        )
        if not is_pending and not text.startswith("/"):
            # Commands must begin with '/'. Normal messages are not treated as commands.
            return

        try:
            if message.user.id in self.pending_playlist_download:
                command_name = "dlp"
                arg = message.text
                del self.pending_playlist_download[message.user.id]
            elif message.user.id in self.pending_ads_option:
                command_name = "ads"
                arg = message.text
                del self.pending_ads_option[message.user.id]
            else:
                command_name, arg = self.parse_command(message.text)
            
            logging.info(f"Executing command '{command_name}' with args '{arg}' from user {message.user.username}")
            if self.check_access(message.user, command_name):
                command_class = self.get_command(command_name, message.user)
                command = command_class(self)
                self.current_command_id = id(command)
                result = command(arg, message.user)
                if result:
                    response_started_at = time.perf_counter()
                    self.ttclient.send_message(
                        result,
                        message.user,
                    )
                    response_elapsed_ms = (
                        time.perf_counter() - response_started_at
                    ) * 1000
                    response_preview = str(result).replace("\n", "\\n")[:300]
                    logging.info(
                        "[PlaybackTiming] command_response_sent "
                        f"command={command_name} "
                        f"send_ms={response_elapsed_ms:.2f} "
                        f"response={response_preview!r}"
                    )
        except errors.InvalidArgumentError:
            self.ttclient.send_message(
                self.help(command_name, message.user),
                message.user,
            )
        except errors.AccessDeniedError as e:
            self.ttclient.send_message(str(e), message.user)
        except (errors.ParseCommandError, errors.UnknownCommandError):
            self.ttclient.send_message(
                self.translator.translate('Unknown command. Send "/h" for help.'),
                message.user,
            )
        except Exception as e:
            logging.error("", exc_info=True)
            self.ttclient.send_message(
                self.translator.translate("Error: {}").format(str(e)),
                message.user,
            )

    def check_access(self, user: User, command: str) -> bool:
        if (
            not user.is_admin and user.type != UserType.Admin
        ) or app_vars.app_name in user.client_name:
            if app_vars.app_name in user.client_name:
                raise errors.AccessDeniedError("")
            elif user.is_banned:
                raise errors.AccessDeniedError(
                    self.translator.translate("You are banned"),
                )
            elif user.channel.id != self.ttclient.channel.id and command != "jc":
                raise errors.AccessDeniedError(
                    self.translator.translate("You are not in bot's channel"),
                )
            elif self.locked:
                raise errors.AccessDeniedError(
                    self.translator.translate("Bot is locked"),
                )
            elif command in self.config.general.blocked_commands:
                raise errors.AccessDeniedError(
                    self.translator.translate("This command is blocked"),
                )
            elif command == "adh" or command in self.admin_commands_dict:
                raise errors.AccessDeniedError(
                    self.translator.translate("Only administrators can use this command"),
                )
            else:
                return True
        else:
            return True

    def get_command(self, command: str, user: User) -> Any:
        if command in self.commands_dict:
            return self.commands_dict[command]
        elif (
            user.is_admin or user.type == UserType.Admin
        ) and command in self.admin_commands_dict:
            return self.admin_commands_dict[command]
        else:
            raise errors.UnknownCommandError()

    def help(self, arg: str, user: User) -> str:
        arg = arg.strip().lower()
        if arg.startswith("/"):
            arg = arg[1:]
        is_admin = user.is_admin or user.type == UserType.Admin
        prefix = "/"
        if arg:
            if arg in self.commands_dict:
                return "{}{} {}".format(prefix, arg, self.commands_dict[arg](self).help)
            elif is_admin and arg in self.admin_commands_dict:
                return "{}{} {}".format(prefix, arg, self.admin_commands_dict[arg](self).help)
            else:
                return self.translator.translate("Unknown command")
        else:
            help_strings: List[str] = []
            for i in list(self.commands_dict):
                line = self.help(i, user)
                if i == "ts":
                    help_strings.append(f"\f{line}\f")
                else:
                    help_strings.append(line)
            return "\n".join(help_strings)

    def admin_help(self, arg: str, user: User) -> str:
        arg = arg.strip().lower()
        if arg.startswith("/"):
            arg = arg[1:]
        prefix = "/"
        if arg:
            if arg in self.admin_commands_dict:
                return "{}{} {}".format(prefix, arg, self.admin_commands_dict[arg](self).help)
            else:
                return self.translator.translate("Unknown command")
        else:
            help_strings: List[str] = []
            for i in list(self.admin_commands_dict):
                line = "{}{} {}".format(prefix, i, self.admin_commands_dict[i](self).help)
                if i == "cm":
                    help_strings.append(f"\f{line}\f")
                else:
                    help_strings.append(line)
            return "\n".join(help_strings)

    def parse_command(self, text: str) -> Tuple[str, str]:
        text = text.strip()
        if not text.startswith("/"):
            raise errors.ParseCommandError()
        text = text[1:].lstrip()

        try:
            command = re.findall(re_command, text.split(" ")[0].lower())[0]
        except IndexError:
            raise errors.ParseCommandError()
        arg = " ".join(text.split(" ")[1::])
        return command, arg

    def split_arg(self, arg: str) -> List[str]:
        args = re.split(re_arg_split, arg)
        for i, arg in enumerate(args):
            args[i] = args[i].strip().replace("\\|", "|")
        return args
