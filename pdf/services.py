from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv
import fitz 
import openai
import os
import json
import logging


logger = logging.getLogger(__name__)
load_dotenv()

client = openai.OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    timeout=30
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
        logger.info("Successful AI request")
        return response.choices[0].message.content

    except Exception as e:
        logger.error(f"Error with model request {e}")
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
            logger.info(f"Error opening or reading PDF file {self.file_path}: {e}")
           
    
    

    def ai_summary_generation(self):
        tasks = []
        total_summary = ""

        system_message = (
        "Ти асистент, якому надається словник із номером сторінки та текстом кожної сторінки. "
        "Твоє завдання — створити детальний опис змісту кожної сторінки у вигляді приблизно 8 речень. "
        "Опис має бути інформативним, відображати всі ключові деталі тексту сторінки, без скорочень або спрощень.\n"
        "Вхідні дані мають формат: {1: 'текст сторінки', 2: 'текст сторінки', ...}.\n"
        "Поверни результат у форматі словника з таким самим ключем:\n"
        "{1: 'детальний опис сторінки', 2: 'детальний опис сторінки', ...}.\n"
        "Не вигадуй дані, не об’єднуй кілька сторінок, не пропускай нічого — для кожної сторінки створюй окремий, розгорнутий опис."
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
                    logger.error(f"Error with ThreadPoolExecuter: {e}")
                    

        total_summary = total_summary.strip().replace("\n", " ")
        self.ai_summary = ai_request(
        "Тобі надається словник, де ключ — це номер сторінки, а значення — короткий опис цієї сторінки.\n"
        "Формат вхідних даних:\n"
        "{1: 'опис сторінки', 2: 'опис сторінки', ...}\n\n"
        "Зверни увагу: частини можуть бути не впорядковані за номером сторінки. "
        "Ти повинен самостійно впорядкувати їх у зростаючому порядку (1, 2, 3 і т.д.) перед тим, як почати обробку.\n\n"
        "🔴 Важливо: твоя відповідь має бути лише одним цілісним, узагальненим текстом, який передає зміст усього документа загалом.\n"
        "Не описуй кожну сторінку окремо. Уяви, що ти прочитав увесь документ і тепер переказуєш його суть у вигляді одного зв’язного, логічного тексту."
        "Не розділяй текст на сторінки, не додавай заголовків або нумерації. Просто надай одне велике summary всього документа як єдиного цілого."
        "Не скорочуй і не узагальнюй занадто. Використовуй повну інформацію з кожного опису.\n"
        "Не повертай словник, не розділяй відповідь по сторінках, не додавай заголовків або маркування.\n\n"
        "Об’єднай усі надані описи у послідовну, логічну, зв’язну розповідь. "
        "Не пропускай жодної деталі. Пиши природною, плавною мовою як для людини.",
        total_summary
        )

            
    
        return self.ai_summary 
    
    def process(self):
        self.extract_file_text()
        return self.ai_summary_generation()
    
    