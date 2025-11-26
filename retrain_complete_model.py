
import os
import sys
from optimized_model import train_optimized_model

def main():
    print("=" * 70)
    print("🎯 COMPLETE MODEL RETRAINING")
    print("=" * 70)
    print("\n📋 Training Configuration:")
    print("   • Training on EVERY SINGLE RECORD")
    print("   • All 9 datasets included:")
    print("     1. aggression_parsed_dataset.csv")
    print("     2. attack_parsed_dataset.csv")
    print("     3. kaggle_parsed_dataset.csv")
    print("     4. toxicity_parsed_dataset.csv")
    print("     5. twitter_parsed_dataset.csv")
    print("     6. twitter_racism_parsed_dataset.csv")
    print("     7. twitter_sexism_parsed_dataset.csv")
    print("     8. youtube_parsed_dataset.csv")
    print("     9. genz_cyberbullying_parsed_dataset.csv")
    print("\n   • NO sampling - complete dataset")
    print("   • NO balancing - all records used")
    print("   • 15 epochs with optimized batch size (256)")
    print("   • Faster model architecture for speed")
    print("   • Early stopping if accuracy plateaus")
    print("\n⏱️  Estimated time: 5-8 minutes (optimized for speed)")
    print("=" * 70)
    
    # Check if datasets exist
    datasets = [
        'aggression_parsed_dataset.csv',
        'attack_parsed_dataset.csv',
        'kaggle_parsed_dataset.csv',
        'toxicity_parsed_dataset.csv',
        'twitter_parsed_dataset.csv',
        'twitter_racism_parsed_dataset.csv',
        'twitter_sexism_pared_dataset.csv',
        'youtube_parsed_dataset.csv',
        'genz_cyberbullying_parsed_dataset.csv'
    ]
    
    print("\n📂 Checking dataset files...")
    missing_datasets = []
    for dataset in datasets:
        if os.path.exists(dataset):
            size = os.path.getsize(dataset) / (1024 * 1024)  # Size in MB
            print(f"   ✅ {dataset} ({size:.2f} MB)")
        else:
            print(f"   ❌ {dataset} - NOT FOUND")
            missing_datasets.append(dataset)
    
    if missing_datasets:
        print(f"\n⚠️  Warning: {len(missing_datasets)} dataset(s) missing")
        print("   Training will proceed with available datasets")
    
    # Confirm before training
    print("\n" + "=" * 70)
    response = input("🚀 Start training on complete dataset? (yes/no): ").strip().lower()
    
    if response not in ['yes', 'y']:
        print("❌ Training cancelled")
        return
    
    print("\n" + "=" * 70)
    print("🚀 STARTING COMPLETE MODEL TRAINING")
    print("=" * 70)
    
    try:
        # Train model
        analyzer, accuracy = train_optimized_model()
        
        print("\n" + "=" * 70)
        print("✅ TRAINING COMPLETED SUCCESSFULLY")
        print("=" * 70)
        print(f"\n📊 Final Results:")
        print(f"   • Model Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
        print(f"   • Target Accuracy: 0.9700 (97.00%)")
        
        if accuracy >= 0.97:
            print(f"   • Status: 🏆 SUCCESS - Target achieved!")
        else:
            print(f"   • Status: ⚠️  Below target by {(0.97 - accuracy)*100:.2f}%")
        
        print(f"\n💾 Model Files:")
        print(f"   • optimized_model.h5 (trained model)")
        print(f"   • optimized_tokenizer.pkl (tokenizer)")
        
        print(f"\n🎯 Model is ready to use!")
        print("=" * 70)
        
    except KeyboardInterrupt:
        print("\n\n❌ Training interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error during training: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
