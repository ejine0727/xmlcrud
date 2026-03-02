from django.http import HttpResponse, HttpResponseNotFound, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from .models import Product
import xmltodict
from dicttoxml import dicttoxml

# Helper function to ensure consistent XML root naming
def to_xml(data, root='response'):
    return dicttoxml(data, custom_root=root, attr_type=False)

@csrf_exempt
def product_list(request):
    """
    Handles:
    1. CREATE (POST): Receives XML, saves to MySQL, returns XML response.
    2. READ ALL (GET): Fetches all products, returns as XML list.
    """
    # --- CREATE (POST) ---
    if request.method == 'POST':
        try:
            # Parse XML request body
            data = xmltodict.parse(request.body)['root']
            
            product = Product.objects.create(
                name=data['name'],
                description=data['description'],
                price=data['price']
            )
            
            response_data = {
                'status': 'success',
                'message': 'Product Created Successfully',
                'id': product.id
            }
            return HttpResponse(to_xml(response_data), content_type='application/xml', status=201)
            
        except Exception as e:
            error_data = {'status': 'error', 'message': str(e)}
            return HttpResponseBadRequest(to_xml(error_data), content_type='application/xml')

    # --- READ ALL (GET) ---
    elif request.method == 'GET':
        products = list(Product.objects.all().values())
        # item_func='product' ensures each list item is wrapped in <product> tags
        xml_output = dicttoxml(products, custom_root='products', item_func=lambda x: 'product', attr_type=False)
        return HttpResponse(xml_output, content_type='application/xml')

@csrf_exempt
def product_detail(request, pk):
    """
    Handles:
    1. READ SINGLE (GET): Fetches one product by ID.
    2. UPDATE (PUT): Updates existing product using XML data.
    3. DELETE (DELETE): Removes product from MySQL.
    """
    # Attempt to find the product; if not, return XML error
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        error_res = {'status': 'error', 'message': f'Product with ID {pk} not found'}
        return HttpResponseNotFound(to_xml(error_res), content_type='application/xml')

    # --- UPDATE (PUT) ---
    if request.method == 'PUT':
        try:
            data = xmltodict.parse(request.body)['root']
            
            # Update fields if they exist in the XML, otherwise keep old value
            product.name = data.get('name', product.name)
            product.description = data.get('description', product.description)
            product.price = data.get('price', product.price)
            product.save()
            
            res = {'status': 'success', 'message': 'Product updated successfully'}
            return HttpResponse(to_xml(res), content_type='application/xml')
        except Exception as e:
            return HttpResponseBadRequest(to_xml({'status': 'error', 'message': str(e)}), content_type='application/xml')

    # --- DELETE (DELETE) ---
    elif request.method == 'DELETE':
        product.delete()
        res = {'status': 'success', 'message': 'Product deleted successfully'}
        return HttpResponse(to_xml(res), content_type='application/xml')

    # --- READ SINGLE (GET) ---
    elif request.method == 'GET':
        product_data = {
            'id': product.id,
            'name': product.name,
            'description': product.description,
            'price': str(product.price) # Convert decimal to string for XML
        }
        return HttpResponse(to_xml(product_data, root='product'), content_type='application/xml')