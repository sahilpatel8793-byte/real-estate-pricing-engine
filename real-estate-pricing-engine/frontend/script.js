const form = document.getElementById("pricing-form");
const errorBox = document.getElementById("error");
const resultBox = document.getElementById("result");
const summary = document.getElementById("summary");

function row(label, value, extra = "") {
  return `<div class="row ${extra}"><span>${label}</span><strong>${value}</strong></div>`;
}
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorBox.textContent = "";
  resultBox.classList.add("hidden");
  const payload = {
    property_name: document.getElementById("property-name").value.trim(),
    property_price: document.getElementById("price").value,
    category: document.getElementById("category").value,
    coupon_code: document.getElementById("coupon").value.trim() || null
  };
  try {
    const response = await fetch("/calculate", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payload)
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Calculation failed.");
    summary.innerHTML =
      row("Original price", `₹${data.original_price}`) +
      row("Discount total", `₹${data.discount_total}`) +
      row("Coupon discount", `₹${data.coupon_discount}`) +
      row("Taxable amount", `₹${data.taxable_amount}`) +
      row(`GST (${data.gst_rate}%)`, `₹${data.gst_amount}`) +
      row("Final price", `₹${data.final_price}`, "total") +
      row("Record ID", data.record_id);
    resultBox.classList.remove("hidden");
  } catch (error) {
    errorBox.textContent = error.message;
  }
});
