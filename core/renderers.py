from rest_framework.renderers import JSONRenderer
from rest_framework.utils.serializer_helpers import ReturnList

class CustomRenderer(JSONRenderer):
    def render(self, data, accepted_media_type=None, renderer_context=None):
        response = renderer_context['response'] if renderer_context else None
        status_code = response.status_code if response else 200

        # Agar response already 'success' key rakhta hai (e.g., pagination) to usko chhedo mat
        if isinstance(data, dict) and 'success' in data:
            return super().render(data, accepted_media_type, renderer_context)

        # Standard success response wrap
        wrapped_data = {
            'success': True if status_code < 400 else False,
            'data': data
        }

        # Agar error response hai (DRF exception handler se aaya hua)
        if status_code >= 400 and isinstance(data, dict) and 'detail' in data:
            wrapped_data['data'] = data  # already detail, code, etc.
            # Aap chahe to error fields ko alag rakhen
            # wrapped_data['data'] = None
            # wrapped_data['error'] = data
            # Filhaal default rakhne dete hain

        return super().render(wrapped_data, accepted_media_type, renderer_context)