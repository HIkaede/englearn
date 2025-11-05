# Word Import Drop Folder

Place your custom word lists here using filenames such as `words_custom.csv` or `words_new.json`. The backend container mounts this folder at `/app/words`, so you can run commands like:

```bash
sudo docker compose exec backend python import_words.py csv words/words_custom.csv
```

Files in this directory are ignored by default until you reference them in an import command. Keep everything UTF-8 encoded for best results.
