# debian-after-install

A config-driven local installer for Pop!_OS and Ubuntu-like systems.

## What changed in v3

- Package definitions moved into `config/packages.json`
- Bundle selection moved into `config/profiles.json`
- UI is generated dynamically from config
- Install flow checks whether a tool is already installed
- Results now return per-package status and detailed command logs
- Categories and profiles are easy to expand without changing backend code

## Project structure

```text
debian-after-install/
├── app.py
├── build.sh
├── config/
│   ├── packages.json
│   └── profiles.json
├── requirements.txt
├── run.sh
└── web/
    └── index.html
```

## Run locally

```bash
chmod +x run.sh
./run.sh
```

Then open `http://127.0.0.1:3000`.

## Important note about sudo

Most package installs need root privileges. The UI will work without sudo, but installs will usually fail.

For actual installs, start the app with sudo:

```bash
sudo ./run.sh
```

If you do that, the package scripts that add the current user to a group, such as Docker, will try to use `SUDO_USER` first.

## Build a standalone binary

```bash
chmod +x build.sh
./build.sh
```

Output:

```text
dist/debian-after-install
```

## How the config system works

### `config/packages.json`

Each package has:

- `label`: display name
- `description`: shown in the UI
- `category`: grouping in the UI
- `check`: shell command used to detect whether it is already installed
- `install`: list of shell commands executed in order
- `post_install_note`: optional message shown after success or failure

### `config/profiles.json`

Profiles are named bundles that select multiple packages at once.

## Add a new package

Example:

```json
"helm": {
  "label": "Helm",
  "description": "Kubernetes package manager",
  "category": "DevOps",
  "check": "command -v helm",
  "install": [
    "curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash"
  ]
}
```

Then include it in any profile inside `config/profiles.json`.

## Suggested next steps

- Add streaming logs with SSE or WebSockets
- Add shell setup tasks such as git config, SSH keys, aliases, and dotfiles
- Add architecture-aware package definitions
- Add export/import of custom profiles
- Add optional package managers such as Flatpak or Homebrew-on-Linux as alternative install strategies
