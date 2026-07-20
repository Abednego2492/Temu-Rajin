"""Telegram bot for Personal Finance Assistant."""
import logging
import os
from typing import Optional
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from sqlmodel import Session

from finance_assistant.config import get_settings
from finance_assistant.database import get_engine
from finance_assistant.models.finance import User, Transaction, Category, Receipt

logger = logging.getLogger(__name__)

class FinanceTelegramBot:
    def __init__(self):
        self.settings = get_settings()
        self.application = None
        
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start command handler."""
        user = update.effective_user
        await update.message.reply_text(
            f"Halo {user.first_name}! 👋\n\n"
            "Saya adalah asisten keuangan pribadi Anda. Saya bisa membantu Anda:\n"
            "- Mencatat pengeluaran dan pemasukan\n- Mengupload foto struk belanja\n- Melihat laporan keuangan\n- Mengatur anggaran dan target\n\n"
            "Perintah yang tersedia:\n"
            "/start - Tampilkan pesan ini\n"
            "/help - Bantuan penggunaan\n"
            "/balance - Lihat saldo Anda\n"
            "/expense - Catat pengeluaran\n"
            "/income - Catat pemasukan\n"
            "/receipt - Upload foto struk\n"
            "/report - Lihat laporan keuangan"
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Help command handler."""
        await update.message.reply_text(
            "📖 *Panduan Penggunaan Bot*\n\n"
            "💰 *Mencatat Transaksi:*\n"
            "• Kirim pesan: `Penggriz 50000 makan siang`\n"
            "• Bot akan otomatis mendeteksi jumlah dan kategori\n\n"
            "📸 *Upload Struk:*\n"
            "• Kirim foto struk belanja\n"
            "• Bot akan membaca dan mencatat transaksi\n\n"
            "📊 *Lihat Laporan:*\n"
            "• `/balance` - Lihat saldo terkini\n"
            "• `/report` - Lihat laporan mingguan/bulanan\n\n"
            "💡 *Tips:*\n"
            "• Gunakan format: [keterangan] [jumlah]\n"
            "• Contoh: `Transport 15000`, `Gaji 5000000`\n"
            "• Untuk pemasukan, tambahkan kata 'masuk' atau 'pendapatan'\n\n"
            "Butuh bantuan lebih? Hubungi admin!",
            parse_mode='Markdown'
        )
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle text messages for transaction logging."""
        message = update.message
        if not message or not message.text:
            return
            
        text = message.text.strip()
        user_id = update.effective_user.id
        
        # Simple parsing - in production, use NLP
        try:
            # Very basic parsing - improve with NLP later
            parts = text.split()
            if len(parts) >= 2:
                # Assume last part is amount, rest is description
                try:
                    amount = int(parts[-1].replace('.', '').replace(',', ''))
                    description = ' '.join(parts[:-1])
                    
                    # Determine transaction type
                    txn_type = "expense"  # default
                    if any(word in text.lower() for word in ['masuk', 'pendapatan', 'gaji', 'bonus']):
                        txn_type = "income"
                    
                    # Get or create user
                    engine = get_engine()
                    with Session(engine) as session:
                        user = session.query(User).filter(User.telegram_id == user_id).first()
                        if not user:
                            # Ensure we always have a non-null name for the user
                            user_name = update.effective_user.first_name or update.effective_user.username or "Pengguna"
                            user = User(telegram_id=user_id, name=user_name)
                            session.add(user)
                            session.commit()
                            session.refresh(user)
                            
                        # Get default category or create one
                        category = session.query(Category).filter(
                            Category.user_id == user.id,
                            Category.name == "Lainnya"
                        ).first()
                        if not category:
                            category = Category(
                                user_id=user.id,
                                name="Lainnya",
                                cat_type=txn_type,
                                icon="📝"
                            )
                            session.add(category)
                            session.commit()
                            session.refresh(category)
                            
                        # Create transaction
                        transaction = Transaction(
                            user_id=user.id,
                            category_id=category.id,
                            amount=amount,
                            txn_type=txn_type,
                            description=description
                        )
                        session.add(transaction)
                        session.commit()
                        
                        await message.reply_text(
                            f"✅ Transaksi berhasil dicatat!\n\n"
                            f"📝 {description}\n"
                            f"💰 {'+Rp' if txn_type == 'income' else '-Rp'} {amount:,}\n"
                            f"📂 Kategori: {category.name}"
                        )
                        return
                except ValueError:
                    pass  # Not a number
            
            # If parsing fails, ask for clarification
            await message.reply_text(
                "🤔 Saya tidak paham format pesan Anda.\n"
                "Silakan gunakan format:\n"
                "`[Keterangan] [Jumlah]`\n"
                "Contoh: `Makan siang 25000` atau `Gaji 5000000`\n"
                "Untuk pemasukan, tambahkan kata 'masuk' atau 'pendapatan'",
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            await message.reply_text(
                "❌ Maaf, terjadi kesalahan saat memproses pesan Anda. "
                "Silakan coba lagi nanti."
            )
    
    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle photo uploads for receipt processing."""
        message = update.message
        if not message or not message.photo:
            return
            
        user_id = update.effective_user.id
        
        await message.reply_text(
            "📥 Sedang memproses foto struk...\n"
            "Mohon tunggu sebentar sedang saya membaca informasi dari struk."
        )
        
        try:
            # Get the largest photo
            photo = message.photo[-1]
            file = await context.bot.get_file(photo.file_id)
            
            # Download the photo
            file_path = f"/tmp/receipt_{user_id}_{photo.file_id}.jpg"
            await file.download_to_drive(file_path)
            
            # TODO: Process with OCR (pytesseract/paddleocr)
            # For now, simulate processing
            await message.reply_text(
                "📷 Foto diterima! Fitur OCR sedang dalam pengembangan.\n"
                "Silakan ketikan manual jumlah transaksi untuk saat ini.\n"
                "Contoh: `Belanja 75000`\n\n"
                "File foto telah disimpan untuk pemrosesan nanti."
            )
            
            # Clean up temp file
            if os.path.exists(file_path):
                os.remove(file_path)
                
        except Exception as e:
            logger.error(f"Error processing photo: {e}")
            await message.reply_text(
                "❌ Maaf, terjadi kesalahan saat memproses foto. "
                "Silakan coba lagi."
            )
    
    async def balance_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /balance command."""
        user_id = update.effective_user.id
        
        try:
            engine = get_engine()
            with Session(engine) as session:
                user = session.query(User).filter(User.telegram_id == user_id).first()
                if not user:
                    await update.message.reply_text(
                        "Anda belum terdaftar. Silakan kirim pesan terlebih dahulu untuk mendaftar."
                    )
                    return
                
                # Get transactions
                transactions = session.query(Transaction).filter(
                    Transaction.user_id == user.id
                ).all()
                
                total_income = sum(t.amount for t in transactions if t.txn_type == "income")
                total_expense = sum(t.amount for t in transactions if t.txn_type == "expense")
                balance = total_income - total_expense
                
                await update.message.reply_text(
                    f"💰 *Ringkasan Keuangan Anda*\n\n"
                    f"📈 Total Pemasukan: {total_income:,.0f} IDR\n"
                    f"📉 Total Pengeluaran: {total_expense:,.0f} IDR\n"
                    f"💵 Saldo Sekarang: {balance:,.0f} IDR\n\n"
                    f"📊 Jumlah Transaksi: {len(transactions)}",
                    parse_mode='Markdown'
                )
        except Exception as e:
            logger.error(f"Error in balance command: {e}")
            await update.message.reply_text(
                "❌ Terjadi kesalahan saat mengambil data saldo."
            )
    
    async def expense_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /expense command."""
        await update.message.reply_text(
            "💸 Silakan ketikan pengeluaran Anda dalam format:\n"
            "`[Keterangan] [Jumlah]`\n\n"
            "Contoh: `Transport 15000`, `Makan siang 25000`"
        )
    
    async def income_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /income command."""
        await update.message.reply_text(
            "💰 Silakan ketikan pemasukan Anda dalam format:\n"
            "`[Keterangan] [Jumlah] masuk`\n\n"
            "Contoh: `Gaji 5000000 masuk`, `Bonus 2000000 pendapatan`"
        )
    
    async def receipt_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /receipt command."""
        await update.message.reply_text(
            "📎 Silakan kirim foto struk belanja Anda.\n"
            "Saya akan membaca informasi dari struk dan mencatat transaksi secara otomatis."
        )
    
    async def report_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /report command."""
        await update.message.reply_text(
            "📊 Fitur laporan sedang dalam pengembangan.\n"
            "Saat ini Anda bisa menggunakan:\n"
            "/balance - Lihat saldo terkini\n"
            "Atau kunjungi dashboard web untuk laporan lengkap."
        )
    
    def run(self):
        """Start the bot."""
        if not self.settings.telegram_bot_token:
            logger.error("TELEGRAM_BOT_TOKEN not set in environment")
            return
        
        self.application = Application.builder().token(self.settings.telegram_bot_token).build()
        
        # Add handlers
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("balance", self.balance_command))
        self.application.add_handler(CommandHandler("expense", self.expense_command))
        self.application.add_handler(CommandHandler("income", self.income_command))
        self.application.add_handler(CommandHandler("receipt", self.receipt_command))
        self.application.add_handler(CommandHandler("report", self.report_command))
        
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        self.application.add_handler(MessageHandler(filters.PHOTO, self.handle_photo))
        
        # Start the bot
        self.application.run_polling()
        logger.info("Telegram bot started")

# Global bot instance
telegram_bot = FinanceTelegramBot()

def start_telegram_bot():
    """Start the Telegram bot in a separate thread."""
    import threading
    bot_thread = threading.Thread(target=telegram_bot.run, daemon=True)
    bot_thread.start()
    return bot_thread