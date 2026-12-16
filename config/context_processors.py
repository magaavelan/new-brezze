from django.conf import settings


def shop_details(request):
    return {
        "SHOP_NAME": settings.SHOP_NAME,
        "SHOP_PHONE_DISPLAY": settings.SHOP_PHONE_DISPLAY,
        "SHOP_PHONE_NUMBER": settings.SHOP_PHONE_NUMBER,
        "SHOP_PHONE_LINK": settings.SHOP_PHONE_LINK,
        "SHOP_WHATSAPP_NUMBER": settings.SHOP_WHATSAPP_NUMBER,
        "SHOP_WHATSAPP_MESSAGE": settings.SHOP_WHATSAPP_MESSAGE,
        "SHOP_ADDRESS": settings.SHOP_ADDRESS,
        "SHOP_MAP_URL": settings.SHOP_MAP_URL,
        "SHOP_MAP_QUERY": settings.SHOP_MAP_QUERY,
        "SHOP_HOURS": settings.SHOP_HOURS,
        "SHOP_CURRENCY_SYMBOL": settings.SHOP_CURRENCY_SYMBOL,
        "SHOP_CURRENCY_CODE": settings.SHOP_CURRENCY_CODE,
    }
