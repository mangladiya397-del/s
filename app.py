import streamlit as st
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas
from io import BytesIO

# Blockchain logic
class Block:
    def __init__(self, index, student_name, uid, event, prev_hash):
        self.index = index
        self.student_name = student_name
        self.uid = uid
        self.event = event
        self.prev_hash = prev_hash
        self.hash = hash((index, student_name, uid, event, prev_hash))

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, "Genesis", "0", "None", "0")

    def add_block(self, student_name, uid, event):
        prev_block = self.chain[-1]
        new_block = Block(len(self.chain), student_name, uid, event, prev_block.hash)
        self.chain.append(new_block)
        return new_block

    def verify_certificate(self, student_name, uid):
        for block in self.chain:
            if block.student_name.lower() == student_name.lower() and block.uid == uid:
                return True, block
        return False, None


blockchain = Blockchain()

# Function to generate certificate
def generate_certificate(student_name, uid, event):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=landscape(A4))

    width, height = landscape(A4)

    # Border
    c.setLineWidth(4)
    c.rect(30, 30, width - 60, height - 60)

    # CU Logo (top center)
    try:
        c.drawImage("Screenshot 2025-09-26 221419.png", width/2 - 60, height - 150, width=120, height=120, preserveAspectRatio=True)
    except:
        pass

    # Title
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(width/2, height - 180, "Certificate of Participation")

    # Body text
    c.setFont("Helvetica", 14)
    text = f"""
    This is to proudly certify that {student_name}

    has been awarded this certificate in recognition of his/her valuable presence and wholehearted participation in
    {event}, organized by Chandigarh University.

    During the course of this program, he/she has exhibited remarkable enthusiasm, sincerity, and dedication.
    His/Her willingness to learn, active involvement, and positive attitude have contributed significantly
    to the success of the event.

    This certificate is a testimony of his/her genuine efforts and constructive engagement, which have
    left a lasting impression. We truly appreciate the commitment, discipline, and energy demonstrated.

    """
    text_object = c.beginText(80, height - 250)
    for line in text.splitlines():
        text_object.textLine(line)
    c.drawText(text_object)

    # Signatures
    c.setFont("Helvetica-Bold", 12)
    c.drawString(100, 100, "Dr. Vipin Sharma")
    c.setFont("Helvetica", 10)
    c.drawString(100, 85, "HOD")

    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(width - 100, 100, "Dr. Divya Dang")
    c.setFont("Helvetica", 10)
    c.drawRightString(width - 100, 85, "Deputy HOD")

    c.save()
    buffer.seek(0)
    return buffer


# Streamlit UI
st.title("🎓 Chandigarh University - Blockchain Certificate System")

menu = ["Add Certificate", "Verify Certificate", "Blockchain Viewer"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Add Certificate":
    st.subheader("➕ Add New Certificate")
    name = st.text_input("Student Name")
    uid = st.text_input("Student UID (Mandatory)")
    event = st.text_input("Event Name")

    if st.button("Generate & Store"):
        if name and uid:
            block = blockchain.add_block(name, uid, event)
            cert_file = generate_certificate(name, uid, event)
            st.success(f"✅ Certificate generated & added to Blockchain for {name}")
            st.download_button("⬇️ Download Certificate (PDF)", data=cert_file, file_name=f"{name}_certificate.pdf", mime="application/pdf")
        else:
            st.error("⚠️ Name and UID are mandatory!")

elif choice == "Verify Certificate":
    st.subheader("🔍 Verify Certificate")
    name = st.text_input("Enter Student Name")
    uid = st.text_input("Enter Student UID")

    if st.button("Verify"):
        valid, block = blockchain.verify_certificate(name, uid)
        if valid:
            st.success(f"✅ Certificate FOUND for {name} (UID: {uid})")
        else:
            st.error("❌ Certificate NOT Found!")

elif choice == "Blockchain Viewer":
    st.subheader("📜 Blockchain Records")
    for block in blockchain.chain:
        st.write(vars(block))
