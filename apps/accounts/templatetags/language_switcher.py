"""
Template tags for language switching and RTL support.
"""
from django import template
from django.conf import settings
from django.utils.translation import get_language

register = template.Library()


@register.simple_tag
def get_language_info():
    """Get current language information."""
    current_lang = get_language()
    return {
        'current': current_lang,
        'is_rtl': current_lang == 'ar',
        'languages': settings.LANGUAGES,
    }


@register.simple_tag
def get_other_languages():
    """Get other available languages."""
    current_lang = get_language()
    return [lang for lang in settings.LANGUAGES if lang[0] != current_lang]


@register.simple_tag
def is_rtl():
    """Check if current language is RTL."""
    return get_language() == 'ar'


@register.simple_tag
def get_direction():
    """Get text direction for current language."""
    return 'rtl' if get_language() == 'ar' else 'ltr'
