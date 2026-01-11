import segno
import io
from aiogram.types import BufferedInputFile

class QRService:
    @staticmethod
    def generate_upi_qr(upi_id: str, amount: float, name: str = "Bot Payment", test_mode: bool = False) -> BufferedInputFile:
        if test_mode or upi_id == "test@upi":
            # Generate a fake test QR
            content = f"STRICTLY FOR TESTING\nPayable to: {name}\nAmount: ₹{amount}\nThis is not a real UPI QR."
            qr = segno.make(content)
        else:
            # Format: upi://pay?pa=address@upi&pn=Name&am=1.00&cu=INR
            upi_url = f"upi://pay?pa={upi_id}&pn={name}&am={amount}&cu=INR"
            qr = segno.make(upi_url)
        
        out = io.BytesIO()
        qr.save(out, kind='png', scale=10)
        return BufferedInputFile(out.getvalue(), filename="payment_qr.png")

qr_service = QRService()
