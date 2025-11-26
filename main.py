import os
import sys
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    """Main function to start the Instagram Clone"""
    print("🎯 Buddy Chat with LSTM Accuracy")
    print("=" * 50)
    
    try:
        # Import after logging setup
        from app import app, db
        from database import init_db
        
        # 1. Initialize database
        logger.info("Initializing database...")
        with app.app_context():
            init_db()
        logger.info("✅ Database initialized")
        
        # 2. Check/Train AI model
        if not os.path.exists('optimized_model.h5'):
            logger.info("Training optimized AI model for >97% accuracy...")
            logger.info("This may take 2-3 minutes...")
            
            from optimized_model import train_optimized_model
            analyzer, accuracy = train_optimized_model()
            
            print(f"\n🎯 MODEL ACCURACY: {accuracy:.4f} ({accuracy*100:.2f}%)")
            
            if accuracy >= 0.97:
                print(f"🏆 SUCCESS! Model achieved  accuracy requirement!")
                logger.info(f"🏆 SUCCESS! Model achieved {accuracy:.2%} accuracy")
            else:
                print(f"⚠️  Model accuracy is {accuracy*100:.2f}% (target: >97%)")
                logger.info(f"✅ Model trained with {accuracy:.2%} accuracy")
        else:
            logger.info("✅ Optimized model already exists")
            
            # Test existing model accuracy
            try:
                from optimized_model import OptimizedSentimentAnalyzer
                analyzer = OptimizedSentimentAnalyzer()
                if analyzer.load_model('optimized_model.h5', 'optimized_tokenizer.pkl'):
                    # Quick accuracy test with sample data
                    test_samples = [
                        ("I love this amazing post", 0),
                        ("You are stupid and worthless", 1),
                        ("Great work keep it up", 0),
                        ("This is garbage trash", 1),
                        ("Thank you for sharing", 0)
                    ]
                    
                    correct = 0
                    for text, expected in test_samples:
                        score, sentiment = analyzer.predict_sentiment(text)
                        predicted = 1 if score > 0.5 else 0
                        if predicted == expected:
                            correct += 1
                    
                    sample_accuracy = correct / len(test_samples)
                    print(f"\n🎯 LOADED MODEL SAMPLE ACCURACY: {sample_accuracy:.4f} ({sample_accuracy*100:.2f}%)")
                    print(f"📊 Tested on {len(test_samples)} sample comments")
                    
            except Exception as e:
                logger.warning(f"Could not test existing model accuracy: {e}")
        
        # 3. Verify components
        logger.info("Verifying components...")
        
        # Test database
        from models import User
        with app.app_context():
            user_count = User.query.count()
            logger.info(f"✅ Database verified ({user_count} users)")
        
        # Test Enhanced Sentiment Analyzer for exact bullying detection
        try:
            from enhanced_sentiment_analyzer import EnhancedSentimentAnalyzer
            enhanced_analyzer = EnhancedSentimentAnalyzer()
            
            # Test with various comments from Gen Z dataset
            test_cases = [
                ("This is amazing and wonderful!", "clean"),  # Clean content
                ("kill yourself now", "intense"),  # Intense cyberbullying
                ("you are stupid and worthless", "medium"),  # Medium cyberbullying
                ("you're ugly af and mid", "medium"),  # Gen Z medium bullying
                ("this is such a flop, zero riz", "low"),  # Gen Z low bullying
                ("kms right now", "intense"),  # Self-harm coded - intense
                ("go touch grass, cope harder", "low"),  # Gen Z dismissive - low
                ("I love this post, great work!", "clean"),  # Clean content
                ("thank you for sharing this", "clean")  # Clean content
            ]
            
            print(f"\n🧪 TESTING ENHANCED CYBERBULLYING DETECTION (Dataset-Based):")
            for text, expected_level in test_cases:
                result = enhanced_analyzer.analyze_sentiment(text)
                status = "✅" if result.toxicity_level == expected_level else "⚠️"
                cyberbullying_status = "🚨 CYBERBULLYING" if result.is_cyberbullying else "✅ CLEAN"
                patterns = f" | Patterns: {result.patterns_detected}" if result.patterns_detected else ""
                print(f"{status} '{text}' → {result.toxicity_level.upper()} ({cyberbullying_status}) (score: {result.toxicity_score:.3f}){patterns}")
            
            logger.info(f"✅ Enhanced sentiment analyzer verified and tested")
            
            # Also test LSTM model if available
            from optimized_model import OptimizedSentimentAnalyzer
            lstm_analyzer = OptimizedSentimentAnalyzer()
            if lstm_analyzer.load_model('optimized_model.h5', 'optimized_tokenizer.pkl'):
                logger.info(f"✅ LSTM model also loaded as backup")
            else:
                logger.info("ℹ️ LSTM model not available - using enhanced analyzer only")
                
        except Exception as e:
            logger.warning(f"⚠️ Enhanced analyzer issue: {e}")
            print(f"⚠️ Enhanced analyzer issue: {e}")
            
            # Fallback to LSTM model
            try:
                from optimized_model import OptimizedSentimentAnalyzer
                analyzer = OptimizedSentimentAnalyzer()
                if analyzer.load_model('optimized_model.h5', 'optimized_tokenizer.pkl'):
                    logger.info(f"✅ Fallback to LSTM model successful")
                else:
                    logger.warning("⚠️ No AI models available - using keyword fallback")
            except Exception as e2:
                logger.warning(f"⚠️ All AI models failed: {e2}")
        
        # 4. Print instructions
        print_instructions()
        
        # 5. Start Flask app
        logger.info("🚀 Starting Flask application...")
        app.run(debug=True, host='0.0.0.0', port=5001)
        
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        print(f"\n💡 Try: pip install -r requirements.txt")
        sys.exit(1)

def print_instructions():
    """Print usage instructions"""
    print("\n" + "="*60)
    print("🎉 INSTAGRAM CLONE WITH LSTM SENTIMENT ANALYSIS")
    print("="*60)
    print("📍 URL: http://localhost:5001")
    print("👤 Demo Accounts:")
    print("   • Username: demo_user | Password: demo123")
    print("   • Username: testuser | Password: password123")
    print("\n✨ Features:")
    print("   • User signup/login/logout")
    print("   • Create posts with images")
    print("   • 🧪 ENHANCED AI bullying detection (Gen Z dataset-based)")
    print("   • 📊 Dynamic reputation scoring (50.0/50.0)")
    print("   • 🎯 Accurate toxicity classification (clean/low/medium/intense)")
    print("   • Real-time reputation updates (only for cyberbullying)")
    print("   • Community leaderboard")
    print("\n💡 How Cyberbullying Detection Works:")
    print("   1. Dataset-based: Matches comments against Gen Z cyberbullying dataset")
    print("   2. Keyword detection: Identifies toxic patterns and slang")
    print("   3. Clean content is IGNORED - no penalties for positive comments")
    print("   4. Reputation penalties:")
    print("      - Low toxicity: -0.5 to -0.9 points")
    print("      - Medium toxicity: -2.0 to -4.0 points")
    print("      - Intense toxicity: -5.0 to -7.0 points")
    print("   5. Progressive penalties for repeat offenders")
    print("   6. Comments blocked when reputation < 5.0")
    print("\n🔧 Tech Stack:")
    print("   • Backend: Flask + SQLite")
    print("   • AI: Enhanced Multi-Layer Sentiment Analysis")
    print("     - Comprehensive Gen Z slang detection")
    print("     - Coded language pattern recognition")
    print("     - LSTM model backup")
    print("   • Frontend: HTML/CSS/JavaScript with animations")
    print("   • Datasets: 8 toxicity/sentiment datasets + Gen Z patterns")
    print("\nPress Ctrl+C to stop the server")
    print("="*60)

if __name__ == "__main__":
    main()