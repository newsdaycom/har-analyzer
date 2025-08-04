# 🔎 har-analyzer

A lightweight Python tool for analyzing `.har` (HTTP Archive) files by filtering requests to specific domains or domain fragments.

> Designed for developers, QA teams, and network sleuths — fully containerized and easy to automate.

---

## 🚀 Features

- ✅ Parse `.har` files with zero dependencies
- 🔍 Filter by full or partial domain name
- 🐳 Run using Docker Compose
- 📁 Store `.har` files and logs in a mounted `storage/` folder
- 🕓 Local timezone-aware logs (uses `TZ` environment variable)

---

## 📂 Project Structure

```

har-analyzer/
├── docker-compose.yml
├── Dockerfile
├── index.py
├── storage/
│   ├── .gitignore
│   ├── example.com.har
│   └── example.com\_log\_20250804\_113015.txt  # ← auto-generated log file

````

---

## ⚙️ Setup with Docker Compose

### 1. Clone the repo

```bash
git clone https://github.com/yourname/har-analyzer.git
cd har-analyzer
````

### 2. Place HAR files in the `storage/` directory

```bash
mv ~/Downloads/example.har storage/
```

### 3. Configure local timezone (optional but recommended)

Edit your `docker-compose.yml` to include:

```yaml
environment:
  - TZ=America/New_York
```

> You can use any valid [IANA timezone name](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones).

### 4. Build the image

```bash
docker-compose build
```

### 5. Run the analyzer

```bash
docker-compose run --rm har-analyzer /usr/app/storage/example.har google cdn
```

---

## 📝 Output

* A log file will be created in `/usr/app/storage` (mapped to `./storage/` on your machine).
* Filename format:
  `example_log_YYYYMMDD_HHMMSS.txt`
  (e.g., `example.com_log_20250804_113015.txt`)

### 📄 Log Format

```
=== HAR Analysis Log ===
Generated: 2025-08-04 11:30:15 EDT

## Keyword: 'google' (2 matches)
1. [200] GET https://fonts.googleapis.com/css?family=Roboto
2. [304] GET https://ajax.googleapis.com/ajax/libs/jquery/3.5.1/jquery.min.js

## Keyword: 'cdn' (1 matches)
1. [200] GET https://cdn.example.com/assets/style.css
```

---

## 🔒 Gitignore Note

The `storage/` directory is included in the repo but all its contents are excluded:

```txt
# inside storage/.gitignore
*
!.gitignore
```

This prevents you from accidentally committing `.har` files or log output.

---

## 🤝 Attribution

Created by **TC McCarthy**
Script co-developed with ❤️ by **ChatGPT**

---

## 📄 License

MIT License — free to use, modify, and share.
