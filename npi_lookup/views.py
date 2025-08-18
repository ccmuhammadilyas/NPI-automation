from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .npi_service import NPILookupService

@api_view(['GET'])
def api_info(request):
    """
    API Information endpoint
    """
    info = {
        'message': 'NPI Lookup API - Provider Search Only',
        'version': '2.1',
        'endpoints': {
            'api_info': 'GET /api/',
            'provider_lookup': 'POST /api/provider/',
        },
        'provider_lookup_body': {
            'npi_number': 'Search by NPI number (10-digit number) - if provided, name parameters are ignored',
            'first_name': 'Provider first name (required if not using npi_number)',
            'last_name': 'Provider last name (required if not using npi_number)',
            'middle_name': 'Provider middle name (optional)'
        },
        'examples': {
            'provider_by_npi': {
                'method': 'POST',
                'url': '/api/provider/',
                'body': {'npi_number': '1234567890'}
            },
            'provider_by_name': {
                'method': 'POST',
                'url': '/api/provider/',
                'body': {'first_name': 'John', 'last_name': 'Smith'}
            },
            'provider_by_full_name': {
                'method': 'POST',
                'url': '/api/provider/',
                'body': {'first_name': 'John', 'middle_name': 'Michael', 'last_name': 'Smith'}
            }
        },
        'description': 'API for healthcare provider lookups using JSON request bodies'
    }
    return Response(info)

@api_view(['POST'])
def provider_lookup(request):
    """
    Lookup provider by NPI number or name
    JSON Body Parameters:
    - npi_number: 10-digit NPI number (if provided, name parameters are ignored)
    - first_name: Provider first name (required if not using npi_number)
    - last_name: Provider last name (required if not using npi_number) 
    - middle_name: Provider middle name (optional)
    """
    npi_number = request.data.get('npi_number', '').strip() if request.data.get('npi_number') else ''
    first_name = request.data.get('first_name', '').strip() if request.data.get('first_name') else ''
    last_name = request.data.get('last_name', '').strip() if request.data.get('last_name') else ''
    middle_name = request.data.get('middle_name', '').strip() if request.data.get('middle_name') else ''
    
    try:
        # If NPI number is provided, use it for lookup
        if npi_number:
            if not npi_number.isdigit() or len(npi_number) != 10:
                return Response({
                    'success': False,
                    'message': 'NPI number must be a 10-digit number'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            result = NPILookupService.lookup_by_npi(npi_number)
            
            if result['status'] == 'found':
                return Response({
                    'success': True,
                    'search_type': 'npi_number',
                    'data': result['provider_full_data'],
                    'search_params': {
                        'npi_number': npi_number
                    }
                })
            elif result['status'] == 'not found':
                return Response({
                    'success': False,
                    'message': f'No provider found with NPI number: {npi_number}'
                }, status=status.HTTP_404_NOT_FOUND)
            else:
                return Response({
                    'success': False,
                    'error': result.get('details', 'Unknown error occurred')
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Otherwise, search by name
        elif first_name and last_name:
            middle_name = middle_name if middle_name else None
            result = NPILookupService.lookup_by_name(first_name, last_name, middle_name)
            
            if result['status'] == 'found':
                searched_name = f"{first_name} {middle_name or ''} {last_name}".replace('  ', ' ').strip()
                return Response({
                    'success': True,
                    'search_type': 'name',
                    'data': result['results'],
                    'count': len(result['results']),
                    'search_params': {
                        'first_name': first_name,
                        'last_name': last_name,
                        'middle_name': middle_name
                    },
                    'message': f'Found {len(result["results"])} exact matches for "{searched_name}"'
                })
            elif result['status'] == 'not found':
                searched_name = f"{first_name} {middle_name or ''} {last_name}".replace('  ', ' ').strip()
                return Response({
                    'success': False,
                    'message': f'No provider found matching "{searched_name}"'
                }, status=status.HTTP_404_NOT_FOUND)
            else:
                return Response({
                    'success': False,
                    'error': result.get('details', 'Unknown error occurred')
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        else:
            return Response({
                'success': False,
                'message': 'Either provide npi_number OR both first_name and last_name'
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
