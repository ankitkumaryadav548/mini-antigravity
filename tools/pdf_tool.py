import pypdf
import os
from agents.ollama_client import OllamaClient

def extract_pdf_text(pdf_path):
    """
    Extracts plain text from a PDF file.
    """
    if not os.path.exists(pdf_path):
        return f"Error: File '{pdf_path}' does not exist."
        
    text = ""
    try:
        reader = pypdf.PdfReader(pdf_path)
        for i, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text:
                text += f"\n--- Page {i+1} ---\n{page_text}"
        return text.strip()
    except Exception as e:
        return f"Failed to read PDF: {str(e)}"

def chunk_text(text, max_chars=4000):
    """
    Splits text into chunks of a given character length to fit LLM context windows.
    """
    chunks = []
    current_chunk = []
    current_len = 0
    
    for paragraph in text.split('\n'):
        if current_len + len(paragraph) + 1 > max_chars:
            chunks.append("\n".join(current_chunk))
            current_chunk = [paragraph]
            current_len = len(paragraph)
        else:
            current_chunk.append(paragraph)
            current_len += len(paragraph) + 1
            
    if current_chunk:
        chunks.append("\n".join(current_chunk))
        
    return chunks

class PDFTool:
    """
    Performs LLM-based operations on PDF content, handling long texts with chunking.
    """
    def __init__(self, client: OllamaClient, model="tinyllama"):
        self.client = client
        self.model = model

    def summarize(self, pdf_path):
        text = extract_pdf_text(pdf_path)
        if text.startswith("Error") or text.startswith("Failed"):
            return text
            
        chunks = chunk_text(text)
        chunk_summaries = []
        
        for i, chunk in enumerate(chunks):
            prompt = (
                f"Summarize the following document excerpt briefly:\n\n{chunk}\n\nSummary:"
            )
            summary = self.client.generate(
                model=self.model,
                prompt=prompt,
                system_prompt="You are a helpful assistant. Summarize text concisely.",
                options={"temperature": 0.2}
            )
            chunk_summaries.append(f"Section {i+1} Summary: {summary}")
            
        # Combine summaries if there are multiple
        if len(chunk_summaries) == 1:
            return chunk_summaries[0]
            
        combined_prompt = (
            "Here are summaries of different sections of a PDF document:\n\n" +
            "\n\n".join(chunk_summaries) +
            "\n\nCombine these into a single cohesive overall summary of the document (Markdown):"
        )
        return self.client.generate(
            model=self.model,
            prompt=combined_prompt,
            system_prompt="Create a unified summary from section summaries.",
            options={"temperature": 0.3}
        )

    def extract_key_points(self, pdf_path):
        text = extract_pdf_text(pdf_path)
        if text.startswith("Error") or text.startswith("Failed"):
            return text
            
        chunks = chunk_text(text)
        points = []
        for chunk in chunks[:3]: # Limit to first 3 chunks to stay fast
            prompt = (
                f"Extract 3 to 5 key bullet points of core facts/findings from this text:\n\n{chunk}\n\nKey Points:"
            )
            out = self.client.generate(model=self.model, prompt=prompt, options={"temperature": 0.1})
            points.append(out)
            
        return "\n\n".join(points)

    def generate_study_notes(self, pdf_path):
        text = extract_pdf_text(pdf_path)
        if text.startswith("Error") or text.startswith("Failed"):
            return text
            
        chunks = chunk_text(text)
        notes = []
        for chunk in chunks[:3]:
            prompt = (
                f"Create structured, easy-to-read study notes with headers, terms, and explanations based on this text:\n\n{chunk}\n\nStudy Notes:"
            )
            out = self.client.generate(model=self.model, prompt=prompt, options={"temperature": 0.2})
            notes.append(out)
            
        return "\n\n".join(notes)

    def generate_flashcards(self, pdf_path):
        text = extract_pdf_text(pdf_path)
        if text.startswith("Error") or text.startswith("Failed"):
            return text
            
        chunks = chunk_text(text)
        prompt = (
            f"Based on the following text, create 5 flashcards in the format:\n"
            "Q: [Question]\nA: [Answer]\n\n"
            f"Text:\n{chunks[0]}\n\nFlashcards:"
        )
        return self.client.generate(model=self.model, prompt=prompt, options={"temperature": 0.3})

    def answer_question(self, pdf_path, question):
        text = extract_pdf_text(pdf_path)
        if text.startswith("Error") or text.startswith("Failed"):
            return text
            
        chunks = chunk_text(text)
        
        # Look for relevant context by simple keyword matching or just scanning
        # To make it efficient, find the chunk that matches the most keywords of the question
        keywords = [word.lower() for word in question.split() if len(word) > 3]
        best_chunk = chunks[0]
        max_matches = -1
        
        for chunk in chunks:
            chunk_lower = chunk.lower()
            matches = sum(1 for kw in keywords if kw in chunk_lower)
            if matches > max_matches:
                max_matches = matches
                best_chunk = chunk
                
        prompt = (
            f"Answer the user's question using ONLY the provided document context below.\n"
            f"If the answer cannot be found in the context, say 'I cannot find the answer in the document.'\n\n"
            f"Context:\n{best_chunk}\n\n"
            f"Question: {question}\n\n"
            f"Answer:"
        )
        return self.client.generate(
            model=self.model,
            prompt=prompt,
            system_prompt="Answer questions strictly based on the provided text context.",
            options={"temperature": 0.1}
        )
