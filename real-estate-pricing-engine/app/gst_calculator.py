"""GST lookup and calculation from configured slabs."""
from .money import percentage_of

def calculate_gst(taxable_paise, category, gst_slabs):
    slab = next((s for s in gst_slabs if s.get("category") == category), None)
    if slab is None:
        raise ValueError(f"No GST slab configured for category '{category}'.")
    rate = slab["rate"]
    gst_paise = percentage_of(taxable_paise, rate)
    return gst_paise, rate
