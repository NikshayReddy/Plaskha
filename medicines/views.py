from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .services import MedicalAgent
from .models import Medicine
from django.db.models import Q

# Initialize the agent once (or per request, depending on scaling needs)
agent = MedicalAgent()

def chat_view(request):
    return render(request, 'medicines/chat.html')

@csrf_exempt
def chat_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '')
            
            if not user_message:
                return JsonResponse({'error': 'Message is required'}, status=400)
            
            # Get response from the RAG Agent
            response_text = agent.ask(user_message)
            
            return JsonResponse({'response': response_text})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@csrf_exempt
def search_api(request):
    if request.method == 'GET':
        query = request.GET.get('query', '')
        manufacturer = request.GET.get('manufacturer', '')
        max_price = request.GET.get('max_price', '')

        medicines = Medicine.objects.all()

        if query:
            medicines = medicines.filter(name__icontains=query)
        
        if manufacturer:
            medicines = medicines.filter(manufacturer_name__icontains=manufacturer)
            
        if max_price:
            try:
                medicines = medicines.filter(price__lte=float(max_price))
            except ValueError:
                pass # Ignore invalid price
        
        # Limit to 20 results for performance
        results = []
        for med in medicines[:20]:
            # Use the same logic for the frontend search results
            reimbursement_status = agent.get_reimbursement_info(med)
            
            results.append({
                'name': med.name,
                'price': med.price,
                'manufacturer': med.manufacturer_name,
                'composition': f"{med.short_composition1} {med.short_composition2 or ''}".strip(),
                'pack_size': med.pack_size_label,
                'reimbursement_status': reimbursement_status # Add this field
            })
            
        return JsonResponse({'results': results})

    return JsonResponse({'error': 'Method not allowed'}, status=405)
