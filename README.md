# Brew & Bloom Café — GitHub Actions + AWS EC2 project

A small, styled café ordering website built with Flask and SQLite. Customers can browse the menu and submit a simple order. The project is designed for hands-on CI/CD learning.

## Run locally

```bash
python -m venv venv
# Windows PowerShell:
venv\Scripts\Activate.ps1
# Windows CMD:
venv\Scripts\activate.bat
# Linux / WSL:
source venv/bin/activate

pip install -r requirements.txt
pytest -v
python app.py
```

Open http://127.0.0.1:5000

Try ordering a Caramel Cloud Latte. Orders are stored in a local SQLite database (`cafe.db`).

Health endpoint: http://127.0.0.1:5000/health

## API key example

The `/api/menu` endpoint is open locally unless `API_KEY` is configured. Set a key before starting the app:

Linux / WSL:
```bash
export API_KEY='your-local-demo-key'
python app.py
```

Windows PowerShell:
```powershell
$env:API_KEY = "your-local-demo-key"
python app.py
```

Call the API:
```bash
curl http://127.0.0.1:5000/api/menu -H "X-API-Key: your-local-demo-key"
```

## GitHub Actions

Workflow file: `.github/workflows/deploy.yml`

- Runs five automated tests on Python 3.11, 3.12 and 3.13.
- Deployment runs only after all tests pass.
- Deployment runs only on a push to `main`, not on pull requests.
- Copies the app to Ubuntu EC2 over SSH and restarts it using systemd.

## Repository secrets required before deployment

Add these in GitHub → repository Settings → Secrets and variables → Actions:

| Secret | What to put there |
|---|---|
| `EC2_HOST` | EC2 public IPv4 address or public DNS |
| `EC2_USER` | `ubuntu` for standard Ubuntu EC2 |
| `EC2_SSH_KEY` | Entire private key file contents (`.pem`) |
| `APP_SECRET_KEY` | Long random Flask secret |
| `API_KEY` | Long random key used to protect `/api/menu` |

Never commit private keys, real API keys, `.env` files or passwords.

## EC2 setup (we will do this separately, step by step)

Use an Ubuntu EC2 instance. Its security group must allow:
- TCP 22 (SSH) from your own public IP only.
- TCP 8000 (temporary app access) from your own public IP for testing.

After successful deployment:
- Website: `http://EC2_PUBLIC_IP:8000`
- Health: `http://EC2_PUBLIC_IP:8000/health`

For a production service, use HTTPS, a reverse proxy, stricter network access, backups and a managed database. This is a learning deployment, not a production-hardened setup.
