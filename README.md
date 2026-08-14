# פיתון עוזר — PyDevHelper

![banner](docs/banner.svg)

**Windows 10/11** | Python 3.8+ | PyQt6 | מפתח: ישראל אמיתי

כלי עזר למפתחי Python: סורק את הקוד, מזהה ספריות חסרות, מתקין אותן ומקמפל ל-EXE עצמאי — הכל בלחיצה, עם ממשק גרפי מלוטש.

---

## 📥 הורדה והתקנה

| קובץ | קישור |
|---|---|
| `PyDevHelper.exe` | [הורדה ישירה](https://github.com/chezy734-ship-it/pydev-helper/raw/main/dist/PyDevHelper.exe) |

### מהקוד

```bash
pip install PyQt6
python PyDevHelper.py
```

---

## 🚀 שימוש — קמפול קוד Python שלב אחר שלב

1. **סרוק את הקוד** — לשונית קמפול → "בחר קובץ". הכלי מזהה ספריות שאינן מותקנות.
2. **התקן חסרים** — לחצו "התקן חסרים"
3. **צור פקודה** — לחצו "צור פקודה"
4. **קמפל** — לחצו "קמפל!" — הקובץ ייווצר ב-`dist\`
5. **פיזור** — העבירו את הקובץ מהתיקייה `dist\` למחשב היעד

---

## 🔨 קמפול ידני של PyDevHelper עצמו

```bash
pip install pyinstaller

# בסיסי:
pyinstaller --onefile --noconsole --name PyDevHelper PyDevHelper.py

# עם אייקון:
pyinstaller --onefile --noconsole --icon PyDevHelper.ico --name PyDevHelper PyDevHelper.py

# עם UPX (דחיסה — מקטין 40–60%):
pyinstaller --onefile --noconsole --upx-dir upx --name PyDevHelper PyDevHelper.py
```

הורדת UPX: https://github.com/upx/upx/releases — הניחו את `upx.exe` בתיקיית `upx\` ליד הקובץ.

### הסבר פרמטרים

| פרמטר | תפקיד |
|---|---|
| `--onefile` | אורז הכל לקובץ EXE אחד (ההפעלה הראשונה איטית יותר — מחלץ ל-TEMP) |
| `--noconsole` | מסתיר חלון טרמינל (מומלץ לאפליקציות GUI) |
| `--icon` | אייקון מותאם ל-EXE (קובץ .ico בלבד) |
| `--upx-dir` | דחיסה — מקטין את גודל הקובץ |
| `--add-data "src;dest"` | מוסיף קבצים נוספים לתוך ה-EXE |

---

## 🗂️ מבנה תיקיות

```
PyDevHelper/
├── PyDevHelper.py     ← קובץ הכלי
├── PyDevHelper.ico    ← אייקון
├── packages\          ← חבילות להתקנה אופליין
├── upx\               ← upx.exe לדחיסה (אופציונלי)
└── reports\           ← דוחות (נוצר אוטומטית)
```

---

## 💡 טיפים

- הריצו תחילה את הקוד ידנית לוודא שהוא עובד
- ודאו שכל קבצי הנתונים צוינו ב-`--add-data`
- אנטי-וירוס חוסם את ה-EXE? תופעה נפוצה עם PyInstaller — הוסיפו חריג ב-Windows Defender
- לדיבאגינג: הסירו `--noconsole`

---

## 🔄 מה היה לפני ומה שופר

**לפני (הגרסה המקורית):** גרסה 8 — כלי עזר למפתחי Python: סריקת קוד, זיהוי ספריות חסרות, התקנתן וקומפילציה ל-EXE עצמאי.

**מה שופר בגרסה הנוכחית:**
- הקוד עבר ריפקטורינג ושכתוב
- נוסף קובץ `PyDevHelper.spec` לבניית EXE חוזרת
- נבנה ופורסם EXE מוכן (PyDevHelper.exe) ב-`dist/` — הורדה והרצה ללא Python
- נוסף רישיון + README מפורט בעברית עם באנר וקישור הורדה
