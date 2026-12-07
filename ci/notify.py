"""Уведомление (Notification) о результате конвейера. В учебной версии пишет сообщение в файл и в консоль."""
import sys
from pathlib import Path


def main():
    status, stage, commit = sys.argv[1], sys.argv[2], sys.argv[3]
    if status == "success":
        text = f"[Invictus CI] УСПЕХ: конвейер для коммита {commit} прошёл все этапы."
    else:
        text = f"[Invictus CI] ОШИБКА: конвейер для коммита {commit} остановлен на этапе {stage}."
    Path("reports").mkdir(exist_ok=True)
    Path("reports/notification.txt").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
