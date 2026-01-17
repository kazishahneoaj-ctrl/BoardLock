import google.generativeai as genai
import json
import re

class GeminiAPI:
    def __init__(self):
        self.api_key = "AIzaSyCStyR0fgeeawhayG1H6UB9Aah4Fndr-Q8"
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-pro')
    
    def generate_questions(self, chapter_name, subject, language='en'):
        """Generate two board-standard questions for a chapter"""
        
        lang_instruction = "Generate questions in Bengali" if language == 'bn' else "Generate questions in English"
        
        prompt = f"""
        {lang_instruction}.
        
        Generate exactly 2 board-standard questions for:
        Subject: {subject}
        Chapter: {chapter_name}
        
        Requirements:
        - Questions should be HSC level difficulty
        - Include both MCQ and descriptive types
        - Follow NCTB examination pattern
        - Make questions challenging but fair
        
        Format your response as JSON:
        {{
            "questions": [
                "Question 1 text here",
                "Question 2 text here"
            ]
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result['questions']
            else:
                # Fallback questions
                return [
                    f"Explain the key concepts of {chapter_name}.",
                    f"Solve a problem related to {chapter_name}."
                ]
        except Exception as e:
            print(f"Error generating questions: {e}")
            return [
                f"What are the main topics covered in {chapter_name}?",
                f"Provide examples related to {chapter_name}."
            ]
    
    def evaluate_answers(self, questions, answers, language='en'):
        """Evaluate user answers using Gemini"""
        
        lang_instruction = "Respond in Bengali" if language == 'bn' else "Respond in English"
        
        prompt = f"""
        {lang_instruction}.
        
        Evaluate these answers to HSC-level questions:
        
        """
        
        for i, (q, a) in enumerate(zip(questions, answers), 1):
            prompt += f"Question {i}: {q}\nAnswer {i}: {a}\n\n"
        
        prompt += """
        Provide evaluation as JSON:
        {
            "all_correct": true/false,
            "individual_scores": [score1, score2],
            "feedback": "Detailed feedback"
        }
        
        Consider answers correct if they demonstrate good understanding (70%+ accuracy).
        """
        
        try:
            response = self.model.generate_content(prompt)
            json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
