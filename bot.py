#!/usr/bin/env python3
"""
Telegram Bot for Meal Analysis
Integrates with the meal analysis backend API
"""
import os
import logging
import asyncio
from typing import Dict
from io import BytesIO

import aiohttp
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Configuration
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
BACKEND_URL = os.getenv('BACKEND_URL', 'http://localhost:8000')
BACKEND_API_KEY = os.getenv('BACKEND_API_KEY')

# Conversation states
WAITING_FOR_IMAGE = 1
WAITING_FOR_CONTEXT = 2
WAITING_FOR_CLARIFICATION = 3

# User data keys
ANALYSIS_ID_KEY = 'analysis_id'
QUESTIONS_KEY = 'questions'
LANGUAGE_KEY = 'language'
PENDING_IMAGE_KEY = 'pending_image'

# Translations
MESSAGES = {
    'en': {
        'welcome': '👋 Welcome! Send me a photo of your meal and I\'ll analyze its nutritional content.\n\nCommands:\n/start - Start\n/language - Change language\n/help - Help',
        'help': '📸 Send me a meal photo to analyze\n\n🌐 Language: /language\n❓ Help: /help',
        'send_image': '📸 Please send me a photo of your meal',
        'ask_context': '💬 Want to add context? (e.g., "homemade pasta")\n\nSend the context or /skip',
        'processing': '🔍 Analyzing your meal...',
        'skip_context': 'Skipped',
        'analysis_result': '✅ <b>Analysis Complete</b>\n\n',
        'total_nutrition': '\n📊 <b>Total Nutrition:</b>\n🔥 Calories: {calories} kcal\n🥩 Protein: {protein}g\n🍞 Carbs: {carbs}g\n🥑 Fat: {fat}g',
        'confidence': '\n\n📈 Confidence: {confidence}%',
        'notes': '\n\n💡 <i>{notes}</i>',
        'clarification_needed': '❓ <b>Need some clarification</b>\n\nI have a few questions to improve accuracy:',
        'clarification_question': '\n\n<b>Q:</b> {question}\nFood: <i>{food}</i>',
        'select_option': 'Please select an option:',
        'error': '❌ Error: {error}',
        'no_api_key': '⚠️ Backend API key not configured',
        'backend_error': '❌ Backend service error. Please try again.',
        'select_language': '🌐 Select language:',
        'language_changed': '✅ Language changed to English',
    },
    'tr': {
        'welcome': '👋 Hoş geldiniz! Bana yemeğinizin fotoğrafını gönderin, besin değerlerini analiz edeyim.\n\nKomutlar:\n/start - Başlat\n/language - Dil değiştir\n/help - Yardım',
        'help': '📸 Analiz için yemek fotoğrafı gönderin\n\n🌐 Dil: /language\n❓ Yardım: /help',
        'send_image': '📸 Lütfen yemeğinizin fotoğrafını gönderin',
        'ask_context': '💬 Ek bilgi eklemek ister misiniz? (örn: "evde yapılan makarna")\n\nBilgi gönderin veya /skip',
        'processing': '🔍 Yemeğiniz analiz ediliyor...',
        'skip_context': 'Atlandı',
        'analysis_result': '✅ <b>Analiz Tamamlandı</b>\n\n',
        'total_nutrition': '\n📊 <b>Toplam Besin Değeri:</b>\n🔥 Kalori: {calories} kcal\n🥩 Protein: {protein}g\n🍞 Karbonhidrat: {carbs}g\n🥑 Yağ: {fat}g',
        'confidence': '\n\n📈 Güven: %{confidence}',
        'notes': '\n\n💡 <i>{notes}</i>',
        'clarification_needed': '❓ <b>Açıklama gerekiyor</b>\n\nDoğruluğu artırmak için birkaç sorum var:',
        'clarification_question': '\n\n<b>S:</b> {question}\nYemek: <i>{food}</i>',
        'select_option': 'Lütfen bir seçenek seçin:',
        'error': '❌ Hata: {error}',
        'no_api_key': '⚠️ Backend API anahtarı yapılandırılmamış',
        'backend_error': '❌ Backend servis hatası. Lütfen tekrar deneyin.',
        'select_language': '🌐 Dil seçin:',
        'language_changed': '✅ Dil Türkçe olarak değiştirildi',
    }
}


def get_message(lang: str, key: str, **kwargs) -> str:
    """Get translated message"""
    lang = lang if lang in MESSAGES else 'en'
    message = MESSAGES[lang].get(key, MESSAGES['en'][key])
    return message.format(**kwargs) if kwargs else message


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Start command handler"""
    user = update.effective_user
    context.user_data[LANGUAGE_KEY] = 'en'
    
    await update.message.reply_text(
        get_message('en', 'welcome'),
        parse_mode='HTML'
    )
    
    return WAITING_FOR_IMAGE


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Help command handler"""
    lang = context.user_data.get(LANGUAGE_KEY, 'en')
    await update.message.reply_text(
        get_message(lang, 'help'),
        parse_mode='HTML'
    )


async def language_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Language selection command"""
    keyboard = [['English', 'Türkçe']]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    
    lang = context.user_data.get(LANGUAGE_KEY, 'en')
    await update.message.reply_text(
        get_message(lang, 'select_language'),
        reply_markup=reply_markup
    )


async def set_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Set user language"""
    text = update.message.text
    
    if text == 'English':
        context.user_data[LANGUAGE_KEY] = 'en'
        await update.message.reply_text(
            get_message('en', 'language_changed'),
            reply_markup=ReplyKeyboardRemove()
        )
    elif text == 'Türkçe':
        context.user_data[LANGUAGE_KEY] = 'tr'
        await update.message.reply_text(
            get_message('tr', 'language_changed'),
            reply_markup=ReplyKeyboardRemove()
        )


async def handle_image(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle meal image from user"""
    lang = context.user_data.get(LANGUAGE_KEY, 'en')
    
    # Get the largest photo
    photo = update.message.photo[-1]
    
    # Download photo
    photo_file = await photo.get_file()
    photo_bytes = BytesIO()
    await photo_file.download_to_memory(photo_bytes)
    photo_bytes.seek(0)
    
    # Store image temporarily
    context.user_data[PENDING_IMAGE_KEY] = photo_bytes
    
    # Ask for optional context
    await update.message.reply_text(
        get_message(lang, 'ask_context'),
        parse_mode='HTML'
    )
    
    return WAITING_FOR_CONTEXT


async def skip_context(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Skip context and analyze"""
    lang = context.user_data.get(LANGUAGE_KEY, 'en')
    
    await update.message.reply_text(get_message(lang, 'processing'))
    
    # Analyze without context
    return await analyze_meal(update, context, None)


async def handle_context(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle context input and analyze"""
    lang = context.user_data.get(LANGUAGE_KEY, 'en')
    context_text = update.message.text
    
    await update.message.reply_text(get_message(lang, 'processing'))
    
    # Analyze with context
    return await analyze_meal(update, context, context_text)


async def analyze_meal(update: Update, context: ContextTypes.DEFAULT_TYPE, meal_context: str = None) -> int:
    """Send image to backend for analysis"""
    lang = context.user_data.get(LANGUAGE_KEY, 'en')
    
    if not BACKEND_API_KEY:
        await update.message.reply_text(get_message(lang, 'no_api_key'))
        return ConversationHandler.END
    
    photo_bytes = context.user_data.get(PENDING_IMAGE_KEY)
    if not photo_bytes:
        await update.message.reply_text(get_message(lang, 'send_image'))
        return WAITING_FOR_IMAGE
    
    try:
        # Prepare request
        url = f"{BACKEND_URL}/v1/analyze"
        headers = {"Authorization": f"Bearer {BACKEND_API_KEY}"}
        
        data = aiohttp.FormData()
        data.add_field('image', photo_bytes, filename='meal.jpg', content_type='image/jpeg')
        data.add_field('language', lang)
        if meal_context:
            data.add_field('context', meal_context)
        
        # Send to backend
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, data=data) as response:
                if response.status == 200:
                    result = await response.json()
                    
                    # Check if clarification is needed
                    if 'questions' in result:
                        return await handle_pending_clarification(update, context, result)
                    else:
                        await send_analysis_result(update, context, result)
                        return ConversationHandler.END
                else:
                    error_text = await response.text()
                    logger.error(f"Backend error: {response.status} - {error_text}")
                    await update.message.reply_text(get_message(lang, 'backend_error'))
                    return ConversationHandler.END
    
    except Exception as e:
        logger.error(f"Error analyzing meal: {e}")
        await update.message.reply_text(
            get_message(lang, 'error', error=str(e))
        )
        return ConversationHandler.END
    finally:
        # Clean up
        context.user_data.pop(PENDING_IMAGE_KEY, None)


async def handle_pending_clarification(update: Update, context: ContextTypes.DEFAULT_TYPE, result: dict) -> int:
    """Handle pending clarification from backend"""
    lang = context.user_data.get(LANGUAGE_KEY, 'en')
    
    questions = result.get('questions', [])
    if not questions:
        return ConversationHandler.END
    
    # Store for later
    context.user_data[ANALYSIS_ID_KEY] = result['analysis_id']
    context.user_data[QUESTIONS_KEY] = questions
    
    # Show first question
    question = questions[0]
    message = get_message(lang, 'clarification_needed')
    message += get_message(
        lang, 
        'clarification_question',
        question=question['question'],
        food=question.get('food_reference', 'N/A')
    )
    
    # Create keyboard with options
    options = question.get('options', [])
    keyboard = [[opt] for opt in options]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    
    await update.message.reply_text(
        message,
        reply_markup=reply_markup,
        parse_mode='HTML'
    )
    
    return WAITING_FOR_CLARIFICATION


async def handle_clarification_answer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle clarification answer from user"""
    lang = context.user_data.get(LANGUAGE_KEY, 'en')
    answer = update.message.text
    
    analysis_id = context.user_data.get(ANALYSIS_ID_KEY)
    questions = context.user_data.get(QUESTIONS_KEY, [])
    
    if not questions:
        return ConversationHandler.END
    
    # Get current question
    question = questions[0]
    
    # Prepare answer
    clarification_data = {
        "answers": [
            {
                "question_id": question['question_id'],
                "answer": answer
            }
        ]
    }
    
    try:
        # Send to backend
        url = f"{BACKEND_URL}/v1/analyze/{analysis_id}/clarify"
        headers = {
            "Authorization": f"Bearer {BACKEND_API_KEY}",
            "Content-Type": "application/json"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=clarification_data) as response:
                if response.status == 200:
                    result = await response.json()
                    
                    # Check if more clarification needed
                    if 'questions' in result:
                        return await handle_pending_clarification(update, context, result)
                    else:
                        await send_analysis_result(update, context, result)
                        return ConversationHandler.END
                else:
                    await update.message.reply_text(
                        get_message(lang, 'backend_error'),
                        reply_markup=ReplyKeyboardRemove()
                    )
                    return ConversationHandler.END
    
    except Exception as e:
        logger.error(f"Error submitting clarification: {e}")
        await update.message.reply_text(
            get_message(lang, 'error', error=str(e)),
            reply_markup=ReplyKeyboardRemove()
        )
        return ConversationHandler.END


async def send_analysis_result(update: Update, context: ContextTypes.DEFAULT_TYPE, result: dict) -> None:
    """Format and send analysis result to user"""
    lang = context.user_data.get(LANGUAGE_KEY, 'en')
    
    message = get_message(lang, 'analysis_result')
    
    # Add individual foods
    foods = result.get('foods', [])
    for i, food in enumerate(foods, 1):
        message += f"\n<b>{i}. {food['name']}</b>\n"
        message += f"   Portion: {food['portion_description']}"
        if food.get('portion_grams'):
            message += f" ({food['portion_grams']}g)"
        message += f"\n   🔥 {food['calories']} kcal"
        message += f" | 🥩 {food['protein_grams']}g"
        message += f" | 🍞 {food['carbs_grams']}g"
        message += f" | 🥑 {food['fat_grams']}g"
    
    # Add totals
    message += get_message(
        lang,
        'total_nutrition',
        calories=result.get('total_calories', 0),
        protein=result.get('total_protein_grams', 0),
        carbs=result.get('total_carbs_grams', 0),
        fat=result.get('total_fat_grams', 0)
    )
    
    # Add confidence
    confidence = result.get('overall_confidence', 0)
    message += get_message(lang, 'confidence', confidence=int(confidence * 100))
    
    # Add notes if present
    if result.get('notes'):
        message += get_message(lang, 'notes', notes=result['notes'])
    
    await update.message.reply_text(
        message,
        parse_mode='HTML',
        reply_markup=ReplyKeyboardRemove()
    )


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancel conversation"""
    lang = context.user_data.get(LANGUAGE_KEY, 'en')
    await update.message.reply_text(
        '👋 Cancelled. Send /start to begin again.',
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END


def main() -> None:
    """Start the bot"""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not set!")
        return
    
    # Create application
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Add conversation handler
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            WAITING_FOR_IMAGE: [
                MessageHandler(filters.PHOTO, handle_image),
            ],
            WAITING_FOR_CONTEXT: [
                CommandHandler('skip', skip_context),
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_context),
            ],
            WAITING_FOR_CLARIFICATION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_clarification_answer),
            ],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )
    
    application.add_handler(conv_handler)
    application.add_handler(CommandHandler('help', help_command))
    application.add_handler(CommandHandler('language', language_command))
    application.add_handler(MessageHandler(filters.Regex('^(English|Türkçe)$'), set_language))
    
    # Start bot
    logger.info("Starting bot...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()

