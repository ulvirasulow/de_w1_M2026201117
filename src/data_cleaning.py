from decimal import Decimal, InvalidOperation


def clean_amount(value):

    value = value.strip()

    was_corrected = "," in value

    normalized_value = value.replace(",", ".")

    try:

        amount = Decimal(normalized_value)

        if not amount.is_finite():
            raise InvalidOperation

        return amount, was_corrected

    except InvalidOperation:

        return None, False