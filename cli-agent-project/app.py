import gradio as gr
from openai import OpenAI
import sys
from dotenv import load_dotenv
import os

# טעינת משתני סביבה מקובץ .env
load_dotenv()
# שינוי השם למשתנה אחיד
API_KEY = os.getenv("GROQ_API_KEY")

# בדיקה אם המפתח קיים
if not API_KEY:
    print("שגיאה: לא נמצא מפתח API בקובץ .env")

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=API_KEY  # עודכן ל-API_KEY
)

# פרומפט למניעת שגיאות והתאמה לווינדוס
SYSTEM_PROMPT = (
    "You are a Windows PowerShell expert. Convert natural language to CLI commands. "
    "Rules: 1. Return ONLY the executable command. 2. NO explanations. 3. NO markdown backticks. "
    "4. Target: Windows PowerShell. 5. If the request is dangerous, return 'DANGEROUS_COMMAND'."
)


def translate_to_cli(user_input):
    try:
        if not user_input:
            return ""

        prompt_text = str(user_input).strip()

        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt_text}
            ],
            temperature=0
        )

        output = response.choices[0].message.content.strip()
        # ניקוי שאריות של סימני markdown
        output = output.replace("`", "").replace("powershell", "").strip()

        return output
    except Exception as e:
        print(f"Debug Error: {e}")
        return f"שגיאה: וודא שהמפתח תקין. (Error: {str(e)})"


# יצירת הממשק הגרפי
with gr.Blocks(theme=gr.themes.Soft(), title="CLI Agent") as demo:
    gr.Markdown("# 🖥️ CLI Agent - Windows PowerShell")
    gr.Markdown("הזינו הוראה בעברית או אנגלית וקבלו פקודה להרצה.")

    with gr.Row():
        with gr.Column():
            input_text = gr.Textbox(
                label="מה תרצי לעשות?",
                placeholder="למשל: תראה לי את כל קבצי ה-PDF בתיקייה הורדות",
                lines=2
            )
            submit_btn = gr.Button("תרגם לפקודה", variant="primary")

        with gr.Column():
            output_text = gr.Textbox(label="פקודת CLI מוכנה", interactive=False)

    # חיבור הכפתור לפונקציה
    submit_btn.click(fn=translate_to_cli, inputs=input_text, outputs=output_text)

    gr.Examples(
        examples=[
            "תראה לי את רשימת הקבצים",
            "מה כתובת ה-IP שלי?",
            "תמחק את כל קבצי ה-temp בתיקייה",
        ],
        inputs=input_text
    )

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding='utf-8')
    # הרצה - הממשק יפתח בדפדפן בכתובת http://127.0.0.1:7860
    demo.launch()