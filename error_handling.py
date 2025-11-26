import logging
import traceback
from functools import wraps
from flask import jsonify, flash, redirect, url_for, request
from app import app, db

# Configure detailed logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def handle_database_error(func):
    """Decorator to handle database errors"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Database error in {func.__name__}: {str(e)}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            db.session.rollback()
            
            if request.is_json:
                return jsonify({
                    'success': False,
                    'error': 'Database operation failed'
                }), 500
            else:
                flash('An error occurred. Please try again.', 'error')
                return redirect(url_for('feed'))
    return wrapper

def handle_model_error(func):
    """Decorator to handle ML model errors"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Model error in {func.__name__}: {str(e)}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            
            # Return fallback values for model failures
            if 'predict' in func.__name__ or 'analyze' in func.__name__:
                logger.warning("Using fallback sentiment analysis due to model error")
                return 0.5, 'neutral'  # Neutral fallback
            
            if request.is_json:
                return jsonify({
                    'success': False,
                    'error': 'Analysis service temporarily unavailable'
                }), 503
            else:
                flash('Analysis service is temporarily unavailable. Your comment was saved but not analyzed.', 'warning')
                return redirect(request.referrer or url_for('feed'))
    return wrapper

def handle_file_upload_error(func):
    """Decorator to handle file upload errors"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"File upload error in {func.__name__}: {str(e)}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            
            if request.is_json:
                return jsonify({
                    'success': False,
                    'error': 'File upload failed'
                }), 400
            else:
                flash('File upload failed. Please try again with a different file.', 'error')
                return redirect(request.referrer or url_for('feed'))
    return wrapper

class ErrorHandler:
    """Centralized error handling class"""
    
    @staticmethod
    def log_error(error, context=""):
        """Log error with context"""
        logger.error(f"Error {context}: {str(error)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
    
    @staticmethod
    def handle_validation_error(errors, redirect_url=None):
        """Handle validation errors"""
        for error in errors:
            flash(error, 'error')
            logger.warning(f"Validation error: {error}")
        
        if redirect_url:
            return redirect(redirect_url)
        return redirect(request.referrer or url_for('feed'))
    
    @staticmethod
    def handle_api_error(error, status_code=500):
        """Handle API errors"""
        ErrorHandler.log_error(error, "API")
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), status_code
    
    @staticmethod
    def handle_model_fallback(error, fallback_value=None):
        """Handle model errors with fallback"""
        ErrorHandler.log_error(error, "Model")
        logger.warning("Using fallback due to model error")
        
        if fallback_value is not None:
            return fallback_value
        return 0.5, 'neutral'  # Default neutral sentiment

# Enhanced error handlers for Flask app
@app.errorhandler(Exception)
def handle_unexpected_error(error):
    """Handle unexpected errors"""
    ErrorHandler.log_error(error, "Unexpected")
    db.session.rollback()
    
    if request.is_json:
        return jsonify({
            'success': False,
            'error': 'An unexpected error occurred'
        }), 500
    
    flash('An unexpected error occurred. Please try again.', 'error')
    return redirect(url_for('feed'))

@app.errorhandler(ValueError)
def handle_value_error(error):
    """Handle value errors (usually validation)"""
    ErrorHandler.log_error(error, "Validation")
    
    if request.is_json:
        return jsonify({
            'success': False,
            'error': 'Invalid input provided'
        }), 400
    
    flash('Invalid input. Please check your data and try again.', 'error')
    return redirect(request.referrer or url_for('feed'))

# Monitoring and health check
@app.route('/health')
def health_check():
    """Health check endpoint"""
    try:
        # Check database connection
        db.session.execute('SELECT 1')
        
        # Check if AI model is available
        from comments import lstm_analyzer
        model_status = "available" if lstm_analyzer and lstm_analyzer.model else "unavailable"
        
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'ai_model': model_status,
            'timestamp': logger.handlers[0].formatter.formatTime(logging.LogRecord(
                name='health', level=logging.INFO, pathname='', lineno=0,
                msg='', args=(), exc_info=None
            ))
        })
    except Exception as e:
        ErrorHandler.log_error(e, "Health Check")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500

# Request logging middleware
@app.before_request
def log_request_info():
    """Log request information"""
    if not request.endpoint or request.endpoint.startswith('static'):
        return
    
    logger.info(f"Request: {request.method} {request.url} from {request.remote_addr}")
    
    if request.is_json and request.json:
        # Log JSON data (excluding sensitive fields)
        safe_data = {k: v for k, v in request.json.items() 
                    if k not in ['password', 'password_hash', 'confirm_password']}
        logger.info(f"Request data: {safe_data}")

@app.after_request
def log_response_info(response):
    """Log response information"""
    if not request.endpoint or request.endpoint.startswith('static'):
        return response
    
    logger.info(f"Response: {response.status_code} for {request.method} {request.url}")
    return response

# Performance monitoring
import time

@app.before_request
def start_timer():
    """Start request timer"""
    request.start_time = time.time()

@app.after_request
def log_request_time(response):
    """Log request processing time"""
    if hasattr(request, 'start_time'):
        duration = time.time() - request.start_time
        if duration > 1.0:  # Log slow requests (>1 second)
            logger.warning(f"Slow request: {request.method} {request.url} took {duration:.2f}s")
    return response

def init_error_handling():
    """Initialize error handling system"""
    logger.info("Error handling system initialized")
    logger.info("Logging to both file (app.log) and console")
    
    # Test logging
    logger.info("Application starting up...")
    
    return True