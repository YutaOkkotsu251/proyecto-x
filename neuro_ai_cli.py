#!/usr/bin/env python
"""
Neuro AI Command Line Interface.

Interfaz interactiva para interactuar con la API de Neuro AI.
Proporciona comandos para chat, gestión de archivos, generación de imágenes, etc.

Uso:
    python -m neuro_ai_cli [--api-url http://localhost:8000]
    
Comandos:
    login <username> <password>    - Login a API
    register <username> <email>    - Registrar nuevo usuario
    chat <message>                 - Enviar mensaje
    file upload <path>             - Cargar archivo
    file read <file_id>            - Leer archivo
    file delete <file_id>          - Eliminar archivo
    image generate <prompt>        - Generar imagen
    image list                     - Listar imágenes
    history [clear]                - Ver o limpiar historial
    help                           - Mostrar ayuda
    exit/quit                      - Salir del CLI
"""

import sys
import logging
import argparse
from typing import Optional, List
from pathlib import Path
from getpass import getpass

from neuro_ai_client import (
    NeuroAIClient,
    NeuroAIClientError,
    NeuroAIAuthError,
    NeuroAIConnectionError,
)

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


class NeuroAICLI:
    """CLI interactiva para Neuro AI."""

    def __init__(self, api_url: str = "http://localhost:8000") -> None:
        """
        Inicializa el CLI.

        Args:
            api_url (str): URL base de la API.
        """
        self.api_url = api_url
        self.client = NeuroAIClient(api_url)
        self.current_user: Optional[str] = None
        logger.info(f"CLI inicializado para {api_url}")

    def print_header(self) -> None:
        """Imprime encabezado del CLI."""
        print("\n" + "=" * 60)
        print("🤖 NEURO AI - Command Line Interface")
        print("=" * 60)
        if self.current_user:
            print(f"👤 Conectado como: {self.current_user}")
        print('Type "help" para comandos disponibles\n')

    def print_help(self) -> None:
        """Imprime texto de ayuda."""
        print(__doc__)

    def _handle_error(self, error: Exception, context: str) -> None:
        """
        Maneja errores de forma consistente.

        Args:
            error (Exception): Excepción capturada.
            context (str): Contexto del error.
        """
        logger.debug(f"Error en {context}: {error}", exc_info=True)

        if isinstance(error, NeuroAIAuthError):
            print(f"❌ Error de autenticación: {error}")
        elif isinstance(error, NeuroAIConnectionError):
            print(f"❌ Error de conexión: {error}")
            print(f"   Intenta acceder a {self.api_url}")
        elif isinstance(error, NeuroAIClientError):
            print(f"❌ Error de API: {error}")
        else:
            print(f"❌ Error: {error}")

    def cmd_health(self, args: List[str]) -> None:
        """Verifica salud de la API."""
        try:
            health = self.client.health_check()
            print(f"✅ Status de API: {health.get('status', 'ok')}")
        except Exception as e:
            self._handle_error(e, "health_check")

    def cmd_register(self, args: List[str]) -> None:
        """Registra nuevo usuario."""
        if len(args) < 2:
            print("Uso: register <username> <email>")
            return

        username = args[0]
        email = args[1]
        password = getpass("Contraseña: ")

        if not password:
            print("Cancelado")
            return

        try:
            result = self.client.register(username, email, password)
            print(f"✅ Usuario registrado: {username}")
            print("Ahora ingresa con: login <username> <password>")
            logger.info(f"Usuario registrado: {username}")
        except Exception as e:
            self._handle_error(e, "register")

    def cmd_login(self, args: List[str]) -> None:
        """Autentica usuario."""
        if len(args) < 2:
            print("Uso: login <username> <password>")
            return

        username = args[0]
        password = args[1]

        try:
            token = self.client.login(username, password)
            self.current_user = username
            print(f"✅ Conectado como {username}")
            logger.info(f"Login exitoso: {username}")
        except Exception as e:
            self._handle_error(e, "login")

    def cmd_chat(self, args: List[str]) -> None:
        """Envía mensaje de chat."""
        if not self.current_user:
            print("❌ Debes conectarte primero")
            return

        if not args:
            print("Uso: chat <message>")
            return

        message = " ".join(args)

        try:
            print("\n⏳ Procesando...")
            response = self.client.chat(message)

            print(f"\n📝 Respuesta:\n{response.get('response', 'Sin respuesta')}\n")

            if response.get("plan"):
                print(f"🎯 Intenciones detectadas: {', '.join(response['plan'])}")

            if response.get("execution", {}).get("action"):
                print(f"⚙️  Acción: {response['execution']['action']}")
                if response["execution"].get("code"):
                    print(f"📄 Código:\n{response['execution']['code']}")

            if response.get("analysis", {}).get("status"):
                print(f"✓ Análisis: {response['analysis'].get('message', 'Ok')}")

        except Exception as e:
            self._handle_error(e, "chat")

    def cmd_file(self, args: List[str]) -> None:
        """Operaciones con archivos."""
        if not self.current_user:
            print("❌ Debes conectarte primero")
            return

        if not args:
            print("Uso: file [upload|read|delete|list] [args]")
            return

        subcommand = args[0].lower()

        try:
            if subcommand == "upload" and len(args) > 1:
                file_path = Path(args[1])
                if not file_path.exists():
                    print(f"❌ Archivo no encontrado: {file_path}")
                    return

                print(f"⏳ Cargando {file_path.name}...")
                result = self.client.upload_file(str(file_path))
                print(f"✅ Archivo cargado!")
                print(f"File ID: {result['file_id']}")
                print(f"Tamaño: {result.get('size', 'unknown')} bytes")
                logger.info(f"Archivo cargado: {file_path.name}")

            elif subcommand == "read" and len(args) > 1:
                file_id = args[1]
                print(f"⏳ Leyendo archivo...")
                file_info = self.client.read_file(file_id)
                print(f"📄 Contenido (primeros 500 caracteres):")
                print(file_info.content[:500])
                if len(file_info.content) > 500:
                    print(f"... ({len(file_info.content)} caracteres totales)")

            elif subcommand == "delete" and len(args) > 1:
                file_id = args[1]
                self.client.delete_file(file_id)
                print(f"✅ Archivo eliminado: {file_id}")
                logger.info(f"Archivo eliminado: {file_id}")

            elif subcommand == "list":
                # Nota: Implementar en cliente si es necesario
                print("✅ Característica disponible próximamente")

            else:
                print("Uso: file [upload <path>|read <id>|delete <id>|list]")

        except Exception as e:
            self._handle_error(e, f"file_{subcommand}")

    def cmd_image(self, args: List[str]) -> None:
        """Generación de imágenes."""
        if not self.current_user:
            print("❌ Debes conectarte primero")
            return

        if not args:
            print("Uso: image [generate <prompt>|list]")
            return

        subcommand = args[0].lower()

        try:
            if subcommand == "generate":
                prompt = " ".join(args[1:]) if len(args) > 1 else ""
                if not prompt:
                    prompt = input("Descripción de imagen: ")

                if not prompt:
                    print("Cancelado")
                    return

                print(f"⏳ Generando imagen...")
                print("(Puede tomar 30-60 segundos)")
                result = self.client.generate_image(prompt)

                if "path" in result:
                    print(f"✅ Imagen generada!")
                    print(f"📸 Ruta: {result['path']}")
                    print(f"   ID: {result['image_id']}")
                    logger.info(f"Imagen generada para prompt: {prompt[:30]}...")
                else:
                    print(f"ℹ️  {result.get('error', 'Respuesta de generación')}")

            elif subcommand == "list":
                print("⏳ Cargando imágenes...")
                images = self.client.list_images()
                if images:
                    print(f"✅ {len(images)} imágenes encontradas:")
                    for img in images:
                        size_mb = img.get("size", 0) / (1024 * 1024)
                        print(f"  - {img['filename']}: {size_mb:.2f}MB")
                else:
                    print("No hay imágenes aún")

            else:
                print("Uso: image [generate <prompt>|list]")

        except Exception as e:
            self._handle_error(e, f"image_{subcommand}")

    def cmd_history(self, args: List[str]) -> None:
        """Gestiona historial de conversación."""
        if not self.current_user:
            print("❌ Debes conectarte primero")
            return

        action = args[0].lower() if args else None

        try:
            if action == "clear":
                self.client.clear_history()
                print("✅ Historial borrado")
                logger.info("Historial borrado")

            else:
                history = self.client.get_conversation_history()
                if history:
                    print(f"✅ {len(history)} mensajes en historial:\n")
                    for i, msg in enumerate(history[-10:], 1):
                        role_icon = "👤" if msg.role == "user" else "🤖"
                        content_preview = msg.content[:60]
                        print(f"{i}. {role_icon} [{msg.role}] {content_preview}...")
                else:
                    print("Sin mensajes en el historial")

        except Exception as e:
            self._handle_error(e, "history")

    def run_interactive(self) -> None:
        """Ejecuta loop interactivo de comandos."""
        self.print_header()

        while True:
            try:
                user_input = input("🤖 > ").strip()

                if not user_input:
                    continue

                parts = user_input.split(maxsplit=1)
                command = parts[0].lower()
                rest = parts[1] if len(parts) > 1 else ""

                if command in ("exit", "quit"):
                    print("👋 ¡Hasta luego!")
                    break

                elif command == "help":
                    self.print_help()

                elif command in ("status", "health"):
                    self.cmd_health([])

                elif command == "register":
                    args = rest.split() if rest else []
                    self.cmd_register(args)

                elif command == "login":
                    args = rest.split() if rest else []
                    self.cmd_login(args)

                elif command == "chat":
                    args = [rest] if rest else []
                    self.cmd_chat(args)

                elif command == "file":
                    args = rest.split() if rest else []
                    self.cmd_file(args)

                elif command == "image":
                    args = rest.split() if rest else []
                    self.cmd_image(args)

                elif command == "history":
                    args = rest.split() if rest else []
                    self.cmd_history(args)

                else:
                    print(f"❌ Comando desconocido: {command}")
                    print('Escribe "help" para ver comandos disponibles')

            except KeyboardInterrupt:
                print("\n👋 ¡Hasta luego!")
                break
            except Exception as e:
                logger.error(f"Error inesperado: {e}", exc_info=True)
                print(f"❌ Error inesperado: {e}")


def main() -> None:
    """Punto de entrada principal."""
    parser = argparse.ArgumentParser(
        description="Neuro AI - CLI interactiva",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    parser.add_argument(
        "--api-url",
        default="http://localhost:8000",
        help="URL de la API (default: http://localhost:8000)",
    )

    parser.add_argument(
        "--command",
        nargs="*",
        help="Comando a ejecutar (modo interactivo si no se especifica)",
    )

    args = parser.parse_args()

    try:
        cli = NeuroAICLI(api_url=args.api_url)

        if args.command:
            # Ejecutar comando único
            command = args.command[0].lower()
            cmd_args = args.command[1:] if len(args.command) > 1 else []

            if command == "health":
                cli.cmd_health([])
            elif command == "register":
                cli.cmd_register(cmd_args)
            elif command == "login":
                cli.cmd_login(cmd_args)
            elif command == "chat":
                cli.cmd_chat(cmd_args)
            elif command == "file":
                cli.cmd_file(cmd_args)
            elif command == "image":
                cli.cmd_image(cmd_args)
            elif command == "history":
                cli.cmd_history(cmd_args)
            else:
                print(f"Comando desconocido: {command}")
                print('Usa "help" para ver comandos disponibles')
                sys.exit(1)
        else:
            # Modo interactivo
            cli.run_interactive()

    except KeyboardInterrupt:
        print("\n\n👋 Interrumpido por usuario")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Error fatal: {e}", exc_info=True)
        print(f"❌ Error fatal: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
