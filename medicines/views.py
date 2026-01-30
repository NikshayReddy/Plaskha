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
        med_type = request.GET.get('med_type', '')
        status = request.GET.get('status', 'active') # active, discontinued, all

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
        
        # Status Filter
        if status == 'active':
            medicines = medicines.filter(is_discontinued=False)
        elif status == 'discontinued':
            medicines = medicines.filter(is_discontinued=True)
        # if 'all', do nothing
        
        # Medicine Type Filter
        if med_type:
            med_type = med_type.lower()
            if med_type == 'tablet':
                medicines = medicines.filter(Q(name__icontains='tablet') | Q(pack_size_label__icontains='tablet') | Q(name__icontains=' tab ') | Q(pack_size_label__icontains=' tab '))
            elif med_type == 'syrup':
                medicines = medicines.filter(Q(name__icontains='syrup') | Q(pack_size_label__icontains='syrup'))
            elif med_type == 'capsule':
                medicines = medicines.filter(Q(name__icontains='capsule') | Q(pack_size_label__icontains='capsule') | Q(name__icontains=' cap ') | Q(pack_size_label__icontains=' cap '))
            elif med_type == 'injection':
                medicines = medicines.filter(Q(name__icontains='injection') | Q(pack_size_label__icontains='injection') | Q(name__icontains=' inj ') | Q(pack_size_label__icontains=' inj ') | Q(name__icontains='vial') | Q(pack_size_label__icontains='vial'))
            elif med_type == 'drop':
                medicines = medicines.filter(Q(name__icontains='drop') | Q(pack_size_label__icontains='drop'))
            elif med_type == 'topical':
                medicines = medicines.filter(Q(name__icontains='gel') | Q(pack_size_label__icontains='gel') | Q(name__icontains='cream') | Q(pack_size_label__icontains='cream') | Q(name__icontains='ointment') | Q(pack_size_label__icontains='ointment'))
            elif med_type == 'suspension':
                medicines = medicines.filter(Q(name__icontains='suspension') | Q(pack_size_label__icontains='suspension'))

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
                'is_discontinued': med.is_discontinued, # Add this field
                'reimbursement_status': reimbursement_status 
            })
            
        return JsonResponse({'results': results})

    return JsonResponse({'error': 'Method not allowed'}, status=405)
