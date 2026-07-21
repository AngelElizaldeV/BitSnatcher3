import os
import platform
import subprocess
from pathlib import Path


class FolderService:
    """
    Servicio encargado de abrir carpetas utilizando
    el explorador de archivos del sistema operativo.
    """

    @staticmethod
    def open_folder(folder_path: str | Path) -> tuple[bool, str]:
        """
        Abre una carpeta en el explorador del sistema.

        Returns:
            tuple[bool, str]:
                - True y mensaje vacío si se abrió correctamente.
                - False y mensaje de error si ocurrió un problema.
        """

        try:
            path = Path(folder_path).expanduser().resolve()

            if not path.exists():
                path.mkdir(parents=True, exist_ok=True)

            if not path.is_dir():
                return False, f"La ruta no es una carpeta: {path}"

            system_name = platform.system()

            if system_name == "Windows":
                os.startfile(str(path))

            elif system_name == "Darwin":
                subprocess.Popen(
                    ["open", str(path)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )

            elif system_name == "Linux":
                subprocess.Popen(
                    ["xdg-open", str(path)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )

            else:
                return (
                    False,
                    f"Sistema operativo no compatible: {system_name}",
                )

            return True, ""

        except PermissionError:
            return (
                False,
                "No tienes permisos para abrir esta carpeta.",
            )

        except Exception as error:
            return False, str(error)