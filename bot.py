import logging
import asyncio
import time
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from google import genai
from google.genai import errors

# 1. ማዋቀሪያዎች (ያንተ ቁልፎች በትክክል ገብተዋል)
TELEGRAM_BOT_TOKEN = "8871228937:AAE88mpjjWA107ag7N1Nw63BaQkbZX7iE_Y"
GEMINI_API_KEY = "AIzaSyBRrcLUgzmzTomtn5iOHjxn6hmVMDd0dQE"

# የጌሚኒ ክላይንት መፍጠር
ai_client = genai.Client(api_key=GEMINI_API_KEY)

# በኮንሶል ላይ ምን እየተካሄደ እንደሆነ ለማየት ሎግ ማስተካከያ
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# 2. የ /start ትዕዛዝ ሲላክ ምላሽ መስጫ
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ሰላም መላኩ! አዲሱ እና በፓይዘን የተገነባው ቦትህ ዝግጁ ነው። ምን እንወያይ?")

# 3. መልእክት ከሰው ሲመጣ ወደ ጌሚኒ ልኮ ምላሽ ሰጪ ፈንክሽን
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    
    # ለተጠቃሚው ቦቱ እያሰበ መሆኑን ለማሳየት "typing..." ምልክት መላክ
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    # --- የጌሚኒ ጥሪ እና የደህንነት መረብ (Try-Except) ---
    try:
        # ጌሚኒን መጠየቅ
        response = ai_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_text
        )
        # መልሱ በትክክል ከመጣ ለተጠቃሚው መላክ
        await update.message.reply_text(response.text)
        
    except errors.APIError as e:
        # ጌሚኒ በኮታ ምክንያት እምቢ ካለ (429 Error) እዚህ ጋር ይያዛል
        if e.code == 429:
            logging.warning("ጌሚኒ ተጨናንቋል (429 Quota Exceeded)። የ 25 ሰከንድ እረፍት እየወሰድኩ ነው...")
            
            # ለተጠቃሚው በሥርዓት መንገር
            await update.message.reply_text("⚠️ አሁን ትንሽ ጥያቄዎች ስለበዙብኝ ነው፤ እባክህ 25 ሰከንድ ብቻ ጠብቀኝ፣ በራሴ ጊዜ መልሱን እልክልሃለሁ!")
            
            # ኮዱን ለ 25 ሰከንድ በጀርባው ማሳረፍ
            await asyncio.sleep(25)
            
            # ሰዓቱ ሲሞላ ድጋሚ በራሱ ጊዜ መሞከር
            try:
                second_response = ai_client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=user_text
                )
                await update.message.reply_text(second_response.text)
            except Exception:
                await update.message.reply_text("አሁንም ሰርቨሩ አልተከፈተም፣ እባክህ ከአንድ ደቂቃ በኋላ ድጋሚ ሞክር።")
        else:
            # ሌላ የኤፒአይ ስህተት ካለ
            await update.message.reply_text("የሆነ የቴክኒክ ስህተት አጋጥሟል፣ እባክህ ትንሽ ቆይተህ ጻፍልኝ።")
            
    except Exception as e:
        # ማናቸውም ያልታሰቡ አጠቃላይ ስህተቶች ኮዱን እንዳይዘጉት መከላከል
        logging.error(f"ያልታሰበ ስህተት: {e}")
        await update.message.reply_text("ይቅርታ፣ መልስ ለመስጠት አልቻልኩም።")

# 4. ዋናው የቦቱ ማስነሻ ክፍል
def main():
    print("ቦቱ እየነሳ ነው... እባክህ ቴሌግራም ላይ ሄደህ ሞክረው!")
    
    # የቴሌግራም አፕሊক্ষেሽን መገንባት
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # ትዕዛዞችን እና መልእክቶችን ከፈንክሽኖቹ ጋር ማገናኘት
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # ቦቱ ሁልጊዜ ክፍት ሆኖ መልእክት እንዲጠብቅ ማድረግ (Polling)
    app.run_polling()

# እዚህ ጋር በትክክል ተስተካክሏል!
if __name__ == '__main__':
    main()