def cart_context(request):
    """
    Barcha sahifalarda savatchadagi mahsulotlar umumiy sonini (cart_count) beradi.
    """
    cart = request.session.get('cart', {})
    cart_count = sum(int(qty) for qty in cart.values()) if isinstance(cart, dict) else 0
    return {'cart_count': cart_count}
