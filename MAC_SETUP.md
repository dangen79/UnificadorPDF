# Continuar en macOS con VS Code

Instrucciones para descargar esta rama en un Mac, abrirla en VS Code y probar
todo lo desarrollado hasta ahora (single-instance, Quick Action de Finder,
build de la app).

## 1. Requisitos previos

- **Xcode Command Line Tools**: `xcode-select --install`
- **Python 3.11+**: `python3 --version` (si no lo tienes, `brew install python@3.11`)
- **Git**: viene con Xcode Command Line Tools
- **VS Code**: https://code.visualstudio.com/ (o `brew install --cask visual-studio-code`)
- Extension de Python para VS Code (se instala sola al abrir un `.py` y aceptar la sugerencia, o desde el marketplace: `ms-python.python`)

## 2. Acceso al repositorio privado (SSH)

El repositorio es privado (`dangen79/UnificadorPDF`), hace falta una clave SSH
asociada a esa cuenta de GitHub.

```bash
# Genera una clave dedicada (si no tienes ya una que uses para GitHub)
ssh-keygen -t ed25519 -C "dangen79-github-mac" -f ~/.ssh/id_ed25519_dangen79 -N ""

# Anadela al agente SSH
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519_dangen79

# Muestra la clave publica para copiarla
cat ~/.ssh/id_ed25519_dangen79.pub
```

Ve a **https://github.com/settings/ssh/new**, pega la clave publica y guarda.

Si usas una clave dedicada (no la default `~/.ssh/id_ed25519` o `id_rsa`),
anade esto a `~/.ssh/config` para que Git la use automaticamente con GitHub:

```
Host github.com
  HostName github.com
  User git
  IdentityFile ~/.ssh/id_ed25519_dangen79
  IdentitiesOnly yes
```

Verifica la conexion:

```bash
ssh -T git@github.com
# Deberia responder: "Hi dangen79! You've successfully authenticated..."
```

## 3. Clonar y cambiar a la rama

```bash
git clone git@github.com:dangen79/UnificadorPDF.git
cd UnificadorPDF
git checkout feature/explorer-context-menu
```

Abre la carpeta en VS Code:

```bash
code .
```

En VS Code, cuando lo pida, selecciona el interprete de Python del entorno
virtual que crearas en el siguiente paso (`.venv-mac/bin/python`).

## 4. Entorno de desarrollo

```bash
chmod +x scripts/*.sh
./scripts/setup_mac.sh
```

Esto crea `.venv-mac/` e instala `requirements.txt` (PySide6, pypdf, PyMuPDF,
pyinstaller).

Prueba rapida en modo desarrollo (sin empaquetar):

```bash
./scripts/run_mac.sh
```

Deberia abrirse la ventana de Unificador PDF. Prueba arrastrar un par de PDFs
y generar el PDF unido, para confirmar que el flujo base funciona igual que
en Windows.

## 5. Probar que la app acepta PDFs por linea de comandos

```bash
source .venv-mac/bin/activate
python src/main.py /ruta/a/uno.pdf /ruta/a/dos.pdf
```

La ventana deberia abrirse ya con esos dos PDFs cargados en la lista (esto es
lo que despues usara la Quick Action de Finder).

## 6. Probar el mecanismo de single-instance (opcional pero recomendado)

Este es el mismo mecanismo que en Windows soluciona el problema de "una
ventana por PDF". En macOS la Quick Action ya invoca la app una sola vez con
todos los archivos (ver mas abajo), pero conviene verificar que, si por
cualquier motivo se lanzan dos procesos casi a la vez, solo queda una
ventana con todos los PDF:

```bash
source .venv-mac/bin/activate
python src/main.py /ruta/a/uno.pdf &
sleep 0.3
python src/main.py /ruta/a/dos.pdf &
wait
```

Resultado esperado: se abre **una sola** ventana con **ambos** PDF en la
lista (el segundo proceso deberia terminar solo, sin abrir ventana propia).

## 7. Build de la app (.app)

Si solo tienes `assets/icon.ico` o un PNG, genera primero el `.icns`
(recomendado para que el icono se vea bien en macOS):

```bash
./scripts/make_icns.sh
```

Build:

```bash
./scripts/build_mac.sh
```

Salida esperada: `dist/UnificadorPDF.app`. Copiala a `/Applications` (o
`~/Applications`):

```bash
cp -R dist/UnificadorPDF.app /Applications/
```

La primera vez que la abras, macOS puede bloquearla por no estar firmada:
clic derecho -> Abrir -> Abrir (una sola vez).

## 8. Instalar y probar la Quick Action de Finder

```bash
chmod +x scripts/install_quick_action_mac.sh
./scripts/install_quick_action_mac.sh
```

En Finder, selecciona **dos o mas PDF**, clic derecho -> **Quick Actions**
(o **Servicios** en versiones antiguas de macOS) -> **Unir con Unificador
PDF**.

Resultado esperado: se abre una unica ventana de Unificador PDF con todos
los PDF seleccionados ya cargados en la lista, lista para reordenar y unir.

### Si la Quick Action no aparece

El workflow (`scripts/mac/UnificadorPDF.workflow`) se escribio a mano (no se
genero con la app Automator), asi que puede necesitar que macOS lo valide
una vez:

1. Haz doble clic en `scripts/mac/UnificadorPDF.workflow` para abrirlo con
   Automator, ciérralo sin cambiar nada.
2. Vuelve a ejecutar `./scripts/install_quick_action_mac.sh`.
3. Si sigue sin aparecer: **Ajustes del Sistema -> Teclado -> Atajos de
   teclado -> Servicios**, busca "Unir con Unificador PDF" y actívalo si
   esta desmarcado.

Para desinstalar la Quick Action: `./scripts/uninstall_quick_action_mac.sh`.

## 9. Que reportar de vuelta

Cuando pruebes, lo mas util para continuar es confirmar:

- ¿Se abre la app con `run_mac.sh` sin errores?
- ¿El test del paso 5 (argumentos por linea de comandos) carga los PDF
  correctamente?
- ¿El test del paso 6 (single-instance) deja una sola ventana con ambos PDF?
- ¿Aparece la Quick Action en Finder tras instalarla? ¿En "Quick Actions" o
  tuviste que activarla en Servicios?
- ¿Al usarla con 2+ PDF seleccionados se abre una unica ventana con todos
  ellos cargados?
- Cualquier error o traza que salga en la terminal al ejecutar cualquiera de
  los pasos anteriores.
