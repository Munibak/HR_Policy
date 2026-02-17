import os
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import re

def generate_visualizations():
    # Define paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, "docs", "HR_Policy_Document_Comprehensive.txt")
    output_dir = os.path.join(base_dir, "figures")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created output directory: {output_dir}")

    # Read Data
    print(f"Reading data from: {data_path}")
    try:
        with open(data_path, "r", encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        print("Error: Policy document not found!")
        return

    # 1. Generate Word Cloud
    print("Generating Word Cloud...")
    wordcloud = WordCloud(width=1600, height=800, background_color='white', colormap='viridis').generate(text)
    
    plt.figure(figsize=(20,10))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis("off")
    plt.title("Key Terms in HR Policy Knowledge Base", fontsize=20)
    plt.tight_layout(pad=0)
    plt.savefig(os.path.join(output_dir, "wordcloud.png"))
    plt.close()
    print("Saved wordcloud.png")

    # 2. Sentence Length Distribution
    print("Generating Sentence Length Distribution...")
    # Split by . ! ?
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    lengths = [len(s.split()) for s in sentences]
    
    plt.figure(figsize=(12, 6))
    plt.hist(lengths, bins=50, color='#3b82f6', edgecolor='black', alpha=0.7)
    plt.title("Distribution of Sentence Lengths in Policy Documents", fontsize=16)
    plt.xlabel("Number of Words per Sentence", fontsize=12)
    plt.ylabel("Frequency", fontsize=12)
    plt.grid(axis='y', alpha=0.3)
    plt.savefig(os.path.join(output_dir, "sentence_dist.png"))
    plt.close()
    print("Saved sentence_dist.png")

    print(f"✅ Visualizations generated successfully in {output_dir}")

if __name__ == "__main__":
    generate_visualizations()
