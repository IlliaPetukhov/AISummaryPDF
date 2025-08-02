from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv
import fitz 
import openai
import os
import json

load_dotenv()

client = openai.OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)


def ai_request(system_message: str, user_message: str):
    try:
        response = client.chat.completions.create(
        model="openai/gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message}
            ]
        )
        print("Done")
        return response.choices[0].message.content

    except Exception as e:
        print(f"Error with model {e}")
        return f"Error with model {e}"
    


class PdfProcess:
    def __init__(self, file_path: str, chunk_size: int = 3):
        self.file_path = file_path
        self.chunk_size = chunk_size
        self.text_page = []
        self.ai_summary = ""

    def extract_file_text(self):
        try:
            with fitz.open(self.file_path) as file:
                for page in file:
                    self.text_page.append({f"page: {page.number + 1}": f"text: {page.get_text('text')}"})
 
        except Exception as e:
            print(f"Error opening or reading PDF file {self.file_path}: {e}")
    
    

    def ai_summary_generation(self):
        tasks = []
        total_summary = ""

        system_message = (
        "Ти асистент, якому надається словник із номером сторінки та текстом кожної сторінки. "
        "Твоє завдання - створити опис змісту кожної сторінки у вигляді 8 речень. "
        "Вхідні дані мають формат: {1: 'текст сторінки', 2: 'текст сторінки', ...}. "
        "Поверни результат у форматі словника з таким самим ключем: "
        "{1: 'опис сторінки', 2: 'опис сторінки', ...}."
        )

        with ThreadPoolExecutor(max_workers=3) as executor:
            for i in range(0, len(self.text_page), self.chunk_size):
                user_message = json.dumps(self.text_page[i : i + self.chunk_size], ensure_ascii=False)
                tasks.append(executor.submit(ai_request, system_message, user_message))

            for task in as_completed(tasks):
                try:
                    summary = task.result()
                    total_summary += summary + "\n"
                except Exception as e:
                    print(f"Error {e}")

       
        self.ai_summary = ai_request(
            "Тобі надається словник, де ключ — це номер сторінки, а значення — опис цієї сторінки.\n"
            "Формат вхідних даних:\n"
            "{1: 'опис сторінки', 2: 'опис сторінки', ...}\n\n"
            "Зверни увагу: частини можуть бути не впорядковані за номером сторінки. "
            "Ти повинен самостійно впорядкувати їх у зростаючому порядку (1, 2, 3 і т.д.) перед тим, як почати обробку.\n\n"
            "Твоє завдання — на основі всіх наданих описів створити один цілісний, логічно зв’язаний текст, який повністю передає зміст усього документа.\n"
            "Не пропускай жодної деталі. Не додавай нічого зайвого. Об’єднай всю інформацію так, ніби ти стисло переказуєш документ як єдине ціле.\n"
            "Відповідь має бути у вигляді зв’язного тексту без словникового формату та без нумерації сторінок.",
            total_summary
        )
            
    
        return self.ai_summary 
    
    def process(self):
        self.extract_file_text()
        return self.ai_summary_generation()
    
    