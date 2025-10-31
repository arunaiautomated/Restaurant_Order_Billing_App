import streamlit as st
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import tempfile

st.set_page_config(page_title="Restaurant Order Billing App", page_icon="🍽️", layout="centered")

st.markdown("<h1 style='text-align: center;'>🍽️ Restaurant Order & Billing App</h1>", unsafe_allow_html=True)
st.write("---")

# Menu items
menu = {
    "Starters": {
        "Veg Spring Roll": 120,
        "Paneer Tikka": 150,
        "Chicken 65": 180
    },
    "Main Course": {
        "Veg Fried Rice": 160,
        "Butter Chicken": 220,
        "Paneer Butter Masala": 200
    },
    "Desserts": {
        "Gulab Jamun": 90,
        "Ice Cream": 100
    },
    "Beverages": {
        "Lime Soda": 60,
        "Cold Coffee": 120
    }
}

# Initialize session state
if "cart" not in st.session_state:
    st.session_state.cart = []
if "quantities" not in st.session_state:
    st.session_state.quantities = {}
if "show_invoice" not in st.session_state:
    st.session_state.show_invoice = False

st.header("🧾 Select Your Items")

# Display items one by one
for category, items in menu.items():
    st.subheader(f"🍴 {category}")
    for item, price in items.items():
        st.markdown(f"<div style='padding:8px; background-color:#f8f9fa; border-radius:10px; margin-bottom:8px;'>"
                    f"<b>{item}</b> — ₹{price}</div>", unsafe_allow_html=True)
        key_safe = f"{category}_{item}".replace(" ", "_").replace("&", "and")
        qty_key = f"qty_{key_safe}"
        if qty_key not in st.session_state.quantities:
            st.session_state.quantities[qty_key] = 0
        st.session_state.quantities[qty_key] = st.number_input(
            f"Quantity for {item}", min_value=0, step=1, key=qty_key
        )
    st.write("---")

# 🛒 Add to Cart
if st.button("🛒 Add to Cart", use_container_width=True):
    st.session_state.cart = []
    for category, items in menu.items():
        for item, price in items.items():
            key_safe = f"{category}_{item}".replace(" ", "_").replace("&", "and")
            qty_key = f"qty_{key_safe}"
            qty = st.session_state.quantities.get(qty_key, 0)
            if qty > 0:
                st.session_state.cart.append({
                    "Item": item,
                    "Category": category,
                    "Price": price,
                    "Quantity": qty,
                    "Total": price * qty
                })
    if len(st.session_state.cart) > 0:
        st.success("✅ Items added to cart successfully!")
    else:
        st.warning("⚠️ Please select at least one item before adding to cart.")

# 💰 Cart Summary in a table
if len(st.session_state.cart) > 0:
    st.header("🧺 Cart Summary")

    cart_df = pd.DataFrame(st.session_state.cart)
    cart_df.index = range(1, len(cart_df) + 1)

    total_cost = cart_df["Total"].sum()

    st.dataframe(
        cart_df[["Item", "Quantity", "Price", "Total"]],
        hide_index=False,
        use_container_width=True
    )

    st.markdown(
        f"<div style='text-align:center; background-color:#d1e7dd; padding:10px; border-radius:10px; margin-top:10px;'>"
        f"<h3>💵 Total Amount: ₹{total_cost}</h3></div>",
        unsafe_allow_html=True
    )

    # 🧾 Generate Invoice
    if st.button("🧾 Generate Invoice", use_container_width=True):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmpfile:
            c = canvas.Canvas(tmpfile.name, pagesize=letter)
            c.setFont("Helvetica-Bold", 16)
            c.drawString(200, 750, "Restaurant Invoice")
            c.setFont("Helvetica", 12)
            y = 720
            c.drawString(50, y, "Item")
            c.drawString(250, y, "Qty")
            c.drawString(320, y, "Price")
            c.drawRightString(550, y, "Total")
            y -= 20
            c.line(50, y, 550, y)
            y -= 20

            for _, row in cart_df.iterrows():
                c.drawString(50, y, row["Item"])
                c.drawString(260, y, str(row["Quantity"]))
                c.drawString(330, y, f"₹{row['Price']}")
                c.drawRightString(550, y, f"₹{row['Total']}")
                y -= 20

            y -= 10
            c.line(50, y, 550, y)
            y -= 25
            c.drawString(50, y, "Grand Total:")
            c.drawRightString(550, y, f"₹{total_cost}")
            y -= 40
            c.setFont("Helvetica-Oblique", 10)
            c.drawString(50, y, "Thank you for dining with us! 🍽️")
            c.save()

            with open(tmpfile.name, "rb") as f:
                st.download_button(
                    label="⬇️ Download Invoice (PDF)",
                    data=f,
                    file_name="Restaurant_Invoice.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

# 🔄 Reset
if st.button("🔄 Reset Order", use_container_width=True):
    st.session_state.cart = []
    st.session_state.quantities = {}
    st.session_state.show_invoice = False
    st.experimental_rerun()
