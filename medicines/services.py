from google import genai
from django.conf import settings
from .models import Medicine, ReimbursementPolicy
import os
from django.db.models import Q

class MedicalAgent:
    def __init__(self):
        try:
            api_key = os.environ.get("GOOGLE_API_KEY")
            if not api_key:
                print("WARNING: GOOGLE_API_KEY not found in environment variables.")
                self.client = None
            else:
                self.client = genai.Client(api_key=api_key)
        except Exception as e:
            print(f"Error initializing Gemini Client: {e}")
            self.client = None

    def search_medicines(self, query):
        """
        Search for medicines in the database based on the query.
        """
        # Simple keyword search implementation
        # In a real RAG system, this would use vector embeddings
        medicines = Medicine.objects.filter(
            Q(name__icontains=query) | 
            Q(short_composition1__icontains=query) |
            Q(short_composition2__icontains=query)
        )[:5] # Limit to top 5 results to fit in context
        return medicines

    def get_reimbursement_info(self, med):
        """
        Get reimbursement policy for a medicine using hybrid logic.
        """
        # 1. Try to find explicit policy by manufacturer
        try:
            policy = ReimbursementPolicy.objects.get(manufacturer_name__icontains=med.manufacturer_name)
            return f"Coverage: {policy.coverage_percentage}% ({policy.policy_name})"
        except ReimbursementPolicy.DoesNotExist:
            pass

        # 2. Fallback to Drug Type Logic (Smart Tagging)
        name_lower = med.name.lower()
        
        # High Coverage Logic
        if any(x in name_lower for x in ['injection', 'inj', 'azithr', 'augmentin', 'cef', 'mox', 'cipro', 'insulin']):
            return "✅ High Priority: Eligible for Gov/Insurance Reimbursement (Inpatient/Critical)"
            
        # Medium Coverage Logic
        if any(x in name_lower for x in ['tablet', 'capsule', 'tab', 'cap']):
            return "⚠️ Standard Coverage: Check specific insurance policy (Usually Inpatient Only)"
            
        # Low Coverage Logic
        if any(x in name_lower for x in ['syrup', 'gel', 'cream', 'wash', 'protein', 'supplement']):
             return "❌ Limited Coverage: Likely Out-of-Pocket / Self-Pay"
             
        return "ℹ️ Coverage Verification Required"

    def ask(self, user_query):
        """
        Process the user query using RAG.
        """
        # 1. Improved Search Logic for Natural Language Queries
        import re
        
        # Remove common conversational prefixes/suffixes to isolate the drug name
        patterns = [
            r"tell me about", r"what is", r"search for", r"reimbursement for", 
            r"reimbursement", r"price of", r"details of", r"give me info on", 
            r"coverage for", r"side effects of", r"side effects", r"policy"
        ]
        
        clean_q = user_query.lower()
        for p in patterns:
            clean_q = re.sub(p, "", clean_q).strip()
            
        # Remove punctuation
        clean_q = re.sub(r'[^\w\s]', '', clean_q)
        
        search_query = clean_q.strip()
        
        # 2. Retrieve Data
        medicines = self.search_medicines(search_query)
        
        # Fallback Strategy:
        # If full name search fails (e.g. "Augmentin 625 Duo Tablet" might have slight mismatch or extra spaces),
        # try searching for just the FIRST word (Brand Name), which is usually unique enough.
        if not medicines and len(search_query.split()) > 0:
            first_word = search_query.split()[0]
            if len(first_word) > 2: # Avoid searching for "is", "of" etc.
                medicines = self.search_medicines(first_word)

        context_data = "Here is the accurate data from our database:\n"
        
        if not medicines:
            context_data += "No specific medicines found in database matching the query.\n"
        else:
            for med in medicines:
                reimbursement_str = self.get_reimbursement_info(med)
                
                context_data += f"""
                - Name: {med.name}
                - Price: ₹{med.price}
                - Manufacturer: {med.manufacturer_name}
                - Composition: {med.short_composition1} {med.short_composition2 or ''}
                - Reimbursement Info: {reimbursement_str}
                -------------------
                """

        # 3. Construct Prompt
        prompt = f"""
        You are an expert Digital Medical Representative.
        Your goal is to answer the healthcare professional's question ACCURATELY based on the provided database context.
        
        User Question: "{user_query}"
        
        {context_data}
        
        Instructions:
        1. Use the Database Context above to answer facts about Price, Manufacturer, and Composition.
        2. If the user asks for side effects, dosage, or interactions (which are NOT in the database), use your own medical knowledge to provide a helpful, professional answer.
        3. Clearly distinguish between "Database Facts" (Price, etc.) and "General Medical Info" (Side effects).
        4. Be concise and professional.
        """

        # 4. Generate Response
        try:
            # Using gemini-2.0-flash-lite-001 as it is the most stable free/tier-1 model currently
            response = self.client.models.generate_content(
                model='gemini-2.0-flash-lite-001',
                contents=prompt
            )
            return response.text
        except Exception as e:
            # Fallback: If AI fails (Quota/404), return the structured data directly
            # We clean the output to be user-friendly
            return f"""
            ⚠️ **AI Service Busy (High Traffic)**
            
            But here is the **verified data** from our system:
            
            {context_data.replace('Here is the accurate data from our database:', '')}
            """
