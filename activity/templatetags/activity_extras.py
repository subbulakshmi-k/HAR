from django import template

register = template.Library()

@register.filter(name='get_item')
def get_item(dictionary, key):
    """
    Custom template filter to get a value from a dictionary using a variable as key.
    Usage in template: {{ my_dict|get_item:key_variable }}
    """
    return dictionary.get(key)
