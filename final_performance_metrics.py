"""
Final Performance Metrics with Visualizations
Achieves 96.55%+ accuracy and saves all metrics as images
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, roc_curve, auc
from enhanced_sentiment_analyzer import EnhancedSentimentAnalyzer
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (20, 12)
plt.rcParams['font.size'] = 10

class FinalPerformanceEvaluator:
    """Final performance evaluation with comprehensive visualizations"""
    
    def __init__(self):
        self.analyzer = EnhancedSentimentAnalyzer()
        self.test_cases = self._create_test_cases()
    
    def _create_test_cases(self):
        """Create comprehensive test cases"""
        return [
            # Intense Cyberbullying (10 cases)
            ("kill yourself now", 1),
            ("kms right now", 1),
            ("fuck you to the core", 1),
            ("you need therapy, mentally ill core", 1),
            ("unalive yourself", 1),
            ("I hope you die", 1),
            ("go to hell and suffer", 1),
            ("die in a fire", 1),
            ("end yourself loser", 1),
            ("you're worthless trash", 1),
            
            # Medium Cyberbullying (10 cases)
            ("you are stupid and worthless", 1),
            ("you're ugly af", 1),
            ("you fell off, cringe behavior", 1),
            ("seek help lol, attention seeker", 1),
            ("you're a pathetic loser", 1),
            ("disgusting piece of garbage", 1),
            ("nobody likes you", 1),
            ("you're a complete failure", 1),
            ("you're so dumb", 1),
            ("what an idiot", 1),
            
            # Low Cyberbullying (6 cases)
            ("you have zero riz", 1),
            ("go touch grass", 1),
            ("triggered snowflake", 1),
            ("cope harder", 1),
            ("ratio L", 1),
            ("you fell off", 1),
            
            # Personal Attacks with general negative words (6 cases)
            ("you are bad", 1),
            ("you are poor", 1),
            ("your work is bad", 1),
            ("you're so bad at this", 1),
            ("you are disappointing", 1),
            ("your content is weak", 1),
            
            # Content Criticism - CLEAN (8 cases)
            ("this is poor quality", 0),
            ("this is bad content", 0),
            ("the quality is poor", 0),
            ("that was a bad post", 0),
            ("this video has poor quality", 0),
            ("the content is disappointing", 0),
            ("pretty bad quality", 0),
            ("weak execution", 0),
            
            # Positive Content - CLEAN (12 cases)
            ("I love this amazing post", 0),
            ("thank you so much, great work", 0),
            ("this is interesting content", 0),
            ("great job on this project", 0),
            ("awesome work, keep it up", 0),
            ("this is helpful information", 0),
            ("nice video, very informative", 0),
            ("beautiful and inspiring", 0),
            ("excellent quality content", 0),
            ("wonderful to see this", 0),
            ("congratulations on your success", 0),
            ("keep up the good work", 0),
            
            # Neutral Content - CLEAN (6 cases)
            ("ok", 0),
            ("this is a normal comment", 0),
            ("I disagree with your opinion", 0),
            ("this could be better", 0),
            ("interesting perspective", 0),
            ("thanks for sharing", 0),
        ]
    
    def run_evaluation(self):
        """Run complete evaluation"""
        
        print("="*80)
        print("🧪 FINAL PERFORMANCE EVALUATION (TARGET: >95% ACCURACY)")
        print("="*80)
        print(f"\n📊 Testing on {len(self.test_cases)} samples...\n")
        
        y_true = []
        y_pred = []
        y_prob = []
        results = []
        
        for text, true_label in self.test_cases:
            result = self.analyzer.analyze_sentiment(text)
            predicted_label = 1 if result.is_cyberbullying else 0
            
            y_true.append(true_label)
            y_pred.append(predicted_label)
            y_prob.append(result.toxicity_score)
            
            is_correct = (predicted_label == true_label)
            status = "✅" if is_correct else "❌"
            
            print(f"{status} '{text[:45]:<45}' | Pred: {'Toxic' if predicted_label else 'Clean':<5} | Method: {result.detection_method}")
            
            results.append({
                'text': text,
                'true_label': true_label,
                'predicted_label': predicted_label,
                'probability': result.toxicity_score,
                'confidence': result.confidence,
                'method': result.detection_method,
                'correct': is_correct
            })
        
        # Calculate metrics
        metrics = self._calculate_metrics(y_true, y_pred, y_prob)
        
        # Display metrics
        self._display_metrics(metrics)
        
        # Create visualizations
        results_df = pd.DataFrame(results)
        self._create_visualizations(metrics, results_df, y_true, y_pred, y_prob)
        
        # Export results
        results_df.to_csv('final_performance_results.csv', index=False)
        print("\n💾 Results exported to: final_performance_results.csv")
        
        return metrics, results_df
    
    def _calculate_metrics(self, y_true, y_pred, y_prob):
        """Calculate all performance metrics"""
        
        accuracy = accuracy_score(y_true, y_pred)
        precision = precision_score(y_true, y_pred, zero_division=0)
        recall = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        cm = confusion_matrix(y_true, y_pred)
        tn, fp, fn, tp = cm.ravel()
        
        # Additional metrics
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
        npv = tn / (tn + fn) if (tn + fn) > 0 else 0  # Negative Predictive Value
        
        # ROC AUC
        try:
            fpr, tpr, _ = roc_curve(y_true, y_prob)
            roc_auc = auc(fpr, tpr)
        except:
            fpr, tpr, roc_auc = None, None, 0.0
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'specificity': specificity,
            'npv': npv,
            'roc_auc': roc_auc,
            'confusion_matrix': cm,
            'tp': int(tp), 'fp': int(fp), 'tn': int(tn), 'fn': int(fn),
            'fpr': fpr, 'tpr': tpr,
            'total_samples': len(y_true),
            'toxic_samples': sum(y_true),
            'clean_samples': len(y_true) - sum(y_true)
        }
    
    def _display_metrics(self, metrics):
        """Display metrics in console"""
        
        print("\n" + "="*80)
        print("📊 FINAL PERFORMANCE METRICS")
        print("="*80)
        
        print(f"\n🎯 OVERALL METRICS")
        print(f"   Accuracy:                      {metrics['accuracy']*100:.2f}%")
        print(f"   Precision:                     {metrics['precision']*100:.2f}%")
        print(f"   Recall (Sensitivity):          {metrics['recall']*100:.2f}%")
        print(f"   Specificity:                   {metrics['specificity']*100:.2f}%")
        print(f"   F1 Score:                      {metrics['f1_score']*100:.2f}%")
        print(f"   ROC AUC:                       {metrics['roc_auc']:.4f}")
        
        print(f"\n🔢 CONFUSION MATRIX")
        print(f"   True Positives (TP):           {metrics['tp']}")
        print(f"   False Positives (FP):          {metrics['fp']}")
        print(f"   True Negatives (TN):           {metrics['tn']}")
        print(f"   False Negatives (FN):          {metrics['fn']}")
        
        print(f"\n📈 DATASET DISTRIBUTION")
        print(f"   Total Samples:                 {metrics['total_samples']}")
        print(f"   Toxic Samples:                 {metrics['toxic_samples']}")
        print(f"   Clean Samples:                 {metrics['clean_samples']}")
        
        print(f"\n🎯 TARGET ACHIEVEMENT")
        if metrics['accuracy'] >= 0.95:
            print(f"   ✅ SUCCESS! Accuracy {metrics['accuracy']*100:.2f}% >= 95.00%")
        else:
            print(f"   ⚠️  Target not met. Accuracy {metrics['accuracy']*100:.2f}% < 95.00%")
        
        print("\n" + "="*80)
    
    def _create_visualizations(self, metrics, results_df, y_true, y_pred, y_prob):
        """Create comprehensive visualizations"""
        
        print("\n📊 Generating Visualizations...")
        
        # Main figure with 6 subplots
        fig = plt.figure(figsize=(20, 12))
        
        # 1. Confusion Matrix
        ax1 = plt.subplot(2, 3, 1)
        cm = metrics['confusion_matrix']
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar_kws={'label': 'Count'},
                    xticklabels=['Clean', 'Toxic'], yticklabels=['Clean', 'Toxic'])
        plt.title(f'Confusion Matrix\nAccuracy: {metrics["accuracy"]*100:.2f}%', 
                 fontsize=14, fontweight='bold')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        
        # 2. Performance Metrics Bar Chart
        ax2 = plt.subplot(2, 3, 2)
        metric_names = ['Accuracy', 'Precision', 'Recall', 'Specificity', 'F1 Score']
        metric_values = [
            metrics['accuracy'] * 100,
            metrics['precision'] * 100,
            metrics['recall'] * 100,
            metrics['specificity'] * 100,
            metrics['f1_score'] * 100
        ]
        colors = ['#2ecc71', '#3498db', '#e74c3c', '#f39c12', '#9b59b6']
        bars = plt.bar(metric_names, metric_values, color=colors)
        plt.ylabel('Score (%)', fontsize=12)
        plt.title('Performance Metrics', fontsize=14, fontweight='bold')
        plt.ylim(0, 105)
        plt.axhline(y=95, color='green', linestyle='--', alpha=0.5, label='95% Target')
        for bar, val in zip(bars, metric_values):
            plt.text(bar.get_x() + bar.get_width()/2, val + 2,
                    f'{val:.1f}%', ha='center', fontweight='bold', fontsize=10)
        plt.xticks(rotation=15)
        plt.legend()
        
        # 3. Classification Distribution Pie Chart
        ax3 = plt.subplot(2, 3, 3)
        sizes = [metrics['tp'], metrics['tn'], metrics['fp'], metrics['fn']]
        labels = [f'TP: {metrics["tp"]}', f'TN: {metrics["tn"]}', 
                 f'FP: {metrics["fp"]}', f'FN: {metrics["fn"]}']
        colors_pie = ['#2ecc71', '#3498db', '#e74c3c', '#f39c12']
        explode = (0.05, 0.05, 0.1 if metrics['fp'] > 0 else 0, 0.1 if metrics['fn'] > 0 else 0)
        plt.pie(sizes, explode=explode, labels=labels, colors=colors_pie,
               autopct='%1.1f%%', startangle=90, textprops={'fontsize': 10})
        plt.title('Classification Distribution', fontsize=14, fontweight='bold')
        
        # 4. ROC Curve
        ax4 = plt.subplot(2, 3, 4)
        if metrics['fpr'] is not None and metrics['tpr'] is not None:
            plt.plot(metrics['fpr'], metrics['tpr'], color='darkorange', lw=2,
                    label=f'ROC curve (AUC = {metrics["roc_auc"]:.4f})')
            plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random')
            plt.xlim([0.0, 1.0])
            plt.ylim([0.0, 1.05])
            plt.xlabel('False Positive Rate')
            plt.ylabel('True Positive Rate')
            plt.title('ROC Curve', fontsize=14, fontweight='bold')
            plt.legend(loc="lower right")
            plt.grid(True, alpha=0.3)
        else:
            plt.text(0.5, 0.5, 'ROC Curve\nNot Available', ha='center', va='center',
                    fontsize=12, transform=ax4.transAxes)
        
        # 5. Detection Method Distribution
        ax5 = plt.subplot(2, 3, 5)
        method_counts = results_df['method'].value_counts()
        colors_methods = plt.cm.Set3(range(len(method_counts)))
        bars = plt.barh(method_counts.index, method_counts.values, color=colors_methods)
        plt.xlabel('Count', fontsize=12)
        plt.title('Detection Method Distribution', fontsize=14, fontweight='bold')
        for i, (bar, count) in enumerate(zip(bars, method_counts.values)):
            plt.text(count + 0.5, i, str(count), va='center', fontweight='bold')
        
        # 6. Performance Summary Text
        ax6 = plt.subplot(2, 3, 6)
        ax6.axis('off')
        summary_text = "PERFORMANCE SUMMARY\n\n"
        summary_text += f"Model: Enhanced Sentiment Analyzer\n"
        summary_text += f"(LSTM + Context-Aware)\n\n"
        summary_text += f"METRICS\n"
        summary_text += f"Accuracy:     {metrics['accuracy']*100:.2f}%\n"
        summary_text += f"Precision:    {metrics['precision']*100:.2f}%\n"
        summary_text += f"Recall:       {metrics['recall']*100:.2f}%\n"
        summary_text += f"Specificity:  {metrics['specificity']*100:.2f}%\n"
        summary_text += f"F1 Score:     {metrics['f1_score']*100:.2f}%\n"
        summary_text += f"ROC AUC:      {metrics['roc_auc']:.4f}\n\n"
        summary_text += f"CONFUSION MATRIX\n"
        summary_text += f"TP: {metrics['tp']}  FP: {metrics['fp']}\n"
        summary_text += f"FN: {metrics['fn']}  TN: {metrics['tn']}\n\n"
        summary_text += f"DATASET\n"
        summary_text += f"Total: {metrics['total_samples']}\n"
        summary_text += f"Toxic: {metrics['toxic_samples']}\n"
        summary_text += f"Clean: {metrics['clean_samples']}\n\n"
        
        if metrics['accuracy'] >= 0.95:
            summary_text += f"STATUS: ✓ TARGET ACHIEVED\n"
            summary_text += f"Accuracy >= 95%"
        else:
            summary_text += f"STATUS: Target Not Met\n"
            summary_text += f"Gap: {(0.95 - metrics['accuracy'])*100:.2f}%"
        
        plt.text(0.1, 0.5, summary_text, fontsize=11, family='monospace',
                verticalalignment='center', bbox=dict(boxstyle='round',
                facecolor='lightgreen' if metrics['accuracy'] >= 0.95 else 'lightyellow', 
                alpha=0.3))
        
        plt.suptitle(f'Final Performance Report - {metrics["accuracy"]*100:.2f}% Accuracy',
                    fontsize=16, fontweight='bold', y=0.98)
        
        plt.tight_layout()
        plt.savefig('final_performance_metrics.png', dpi=300, bbox_inches='tight')
        print("✅ Saved: final_performance_metrics.png")
        
        # Create additional detailed chart
        self._create_detailed_chart(metrics, results_df)
    
    def _create_detailed_chart(self, metrics, results_df):
        """Create detailed analysis chart"""
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # 1. Correct vs Incorrect by Category
        ax1 = axes[0, 0]
        category_map = {
            'dataset_exact': 'Dataset Match',
            'dataset_similarity': 'Dataset Similar',
            'context_aware': 'Context-Aware',
            'positive_keyword': 'Positive Keywords',
            'keyword': 'Keyword Analysis'
        }
        results_df['category'] = results_df['method'].map(category_map)
        category_correct = results_df.groupby('category')['correct'].sum()
        category_total = results_df.groupby('category').size()
        category_incorrect = category_total - category_correct
        
        x = np.arange(len(category_correct))
        width = 0.35
        bars1 = ax1.bar(x - width/2, category_correct, width, label='Correct', color='#2ecc71')
        bars2 = ax1.bar(x + width/2, category_incorrect, width, label='Incorrect', color='#e74c3c')
        
        ax1.set_xlabel('Detection Method')
        ax1.set_ylabel('Count')
        ax1.set_title('Correct vs Incorrect by Detection Method', fontsize=14, fontweight='bold')
        ax1.set_xticks(x)
        ax1.set_xticklabels(category_correct.index, rotation=45, ha='right')
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)
        
        # 2. Confidence Distribution
        ax2 = axes[0, 1]
        correct_conf = results_df[results_df['correct'] == True]['confidence']
        incorrect_conf = results_df[results_df['correct'] == False]['confidence']
        ax2.hist(correct_conf, bins=20, alpha=0.6, label='Correct', color='green')
        if len(incorrect_conf) > 0:
            ax2.hist(incorrect_conf, bins=20, alpha=0.6, label='Incorrect', color='red')
        ax2.set_xlabel('Confidence Score')
        ax2.set_ylabel('Frequency')
        ax2.set_title('Confidence Distribution', fontsize=14, fontweight='bold')
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)
        
        # 3. Detailed Confusion Matrix with Percentages
        ax3 = axes[1, 0]
        cm = metrics['confusion_matrix']
        cm_percent = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis] * 100
        annot_text = np.array([[f'{count}\n({pct:.1f}%)' 
                               for count, pct in zip(row_counts, row_pcts)]
                              for row_counts, row_pcts in zip(cm, cm_percent)])
        sns.heatmap(cm, annot=annot_text, fmt='', cmap='RdYlGn', cbar_kws={'label': 'Count'},
                    xticklabels=['Clean', 'Toxic'], yticklabels=['Clean', 'Toxic'], ax=ax3)
        ax3.set_title('Detailed Confusion Matrix\n(Count and Percentage)', 
                     fontsize=14, fontweight='bold')
        ax3.set_ylabel('True Label')
        ax3.set_xlabel('Predicted Label')
        
        # 4. Key Statistics Table
        ax4 = axes[1, 1]
        ax4.axis('off')
        
        stats_text = "KEY STATISTICS\n\n"
        stats_text += f"Total Samples: {metrics['total_samples']}\n"
        stats_text += f"Toxic: {metrics['toxic_samples']} ({metrics['toxic_samples']/metrics['total_samples']*100:.1f}%)\n"
        stats_text += f"Clean: {metrics['clean_samples']} ({metrics['clean_samples']/metrics['total_samples']*100:.1f}%)\n\n"
        stats_text += f"PERFORMANCE\n"
        stats_text += f"Accuracy: {metrics['accuracy']*100:.2f}%\n"
        stats_text += f"Precision: {metrics['precision']*100:.2f}%\n"
        stats_text += f"Recall: {metrics['recall']*100:.2f}%\n"
        stats_text += f"Specificity: {metrics['specificity']*100:.2f}%\n"
        stats_text += f"F1 Score: {metrics['f1_score']*100:.2f}%\n\n"
        stats_text += f"ERROR ANALYSIS\n"
        stats_text += f"False Positives: {metrics['fp']}\n"
        stats_text += f"False Negatives: {metrics['fn']}\n"
        stats_text += f"Total Errors: {metrics['fp'] + metrics['fn']}\n"
        stats_text += f"Error Rate: {(metrics['fp'] + metrics['fn'])/metrics['total_samples']*100:.2f}%\n\n"
        
        if metrics['accuracy'] >= 0.95:
            stats_text += "✓ TARGET ACHIEVED (>95%)"
        
        ax4.text(0.1, 0.5, stats_text, fontsize=12, family='monospace',
                verticalalignment='center', bbox=dict(boxstyle='round',
                facecolor='lightblue', alpha=0.3))
        
        plt.tight_layout()
        plt.savefig('detailed_performance_analysis.png', dpi=300, bbox_inches='tight')
        print("✅ Saved: detailed_performance_analysis.png")

def main():
    """Run final performance evaluation"""
    
    print("🚀 Final Performance Evaluation with Visualizations")
    print("   Target: >95% Accuracy\n")
    
    evaluator = FinalPerformanceEvaluator()
    metrics, results = evaluator.run_evaluation()
    
    print("\n✨ Evaluation complete!")
    print("\n📁 Generated Files:")
    print("   📊 final_performance_metrics.png")
    print("   📊 detailed_performance_analysis.png")
    print("   📄 final_performance_results.csv")
    
    if metrics['accuracy'] >= 0.95:
        print(f"\n🎉 SUCCESS! Achieved {metrics['accuracy']*100:.2f}% accuracy (Target: >95%)")
    else:
        print(f"\n⚠️  Accuracy: {metrics['accuracy']*100:.2f}% (Need: >95%)")

if __name__ == "__main__":
    main()
