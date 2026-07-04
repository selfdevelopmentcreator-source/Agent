import sys
import os
import time
from agent import run_research, get_client, generate_new_topics

def main():
    print("==================================================")
    print("      AI Auto-Researcher Agent (Endless Loop)     ")
    print("==================================================")
    
    # Check if a topic was passed as command line arguments
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        try:
            topic = input("\nEnter research topic (or type '?' for endless autonomous cycle): ").strip()
        except KeyboardInterrupt:
            print("\nExiting...")
            sys.exit(0)
        
    if not topic:
        print("Error: Topic cannot be empty. Please run again.")
        sys.exit(1)
        
    if topic == "?":
        print("\n[System] Entering Endless Autonomous Loop mode!")
        print("[System] Press Ctrl+C at any time to shut down the system.\n")
        
        try:
            client = get_client()
        except Exception as e:
            print(f"[Error] Failed to initialize Gemini Client: {e}")
            sys.exit(1)
            
        past_topics = []
        history_file = "outputs/research_history.txt"
        
        # Load past topics history if it exists
        if os.path.exists(history_file):
            try:
                with open(history_file, "r", encoding="utf-8") as f:
                    past_topics = [line.strip() for line in f if line.strip()]
                print(f"[System] Loaded {len(past_topics)} previously researched topics from history.")
            except Exception as e:
                print(f"[Warning] Failed to load topic history: {e}")
                
        topic_queue = []
        topics_completed_session = 0
        
        try:
            while True:
                # If the queue is empty, generate 5 new topics
                if not topic_queue:
                    print("\n[Planner Agent] Generating new cutting-edge research topics...")
                    new_topics = generate_new_topics(client, past_topics)
                    
                    # Deduplicate topics
                    new_topics = [t for t in new_topics if t not in past_topics and t not in topic_queue]
                    topic_queue.extend(new_topics)
                    
                    print(f"[Planner Agent] Generated {len(new_topics)} new topics: {new_topics}")
                    
                if not topic_queue:
                    print("[Planner Agent] No new unique topics generated. Retrying in 10 seconds...")
                    time.sleep(10)
                    continue
                
                # Fetch next topic from queue
                current_topic = topic_queue.pop(0)
                print("\n" + "="*60)
                print(f"[System] Starting research on: '{current_topic}'")
                print("="*60)
                
                # Execute the research agent on the current topic
                run_research(current_topic)
                
                # Save to history file & past_topics
                past_topics.append(current_topic)
                topics_completed_session += 1
                
                try:
                    os.makedirs("outputs", exist_ok=True)
                    with open(history_file, "a", encoding="utf-8") as f:
                        f.write(current_topic + "\n")
                except Exception as e:
                    print(f"[Warning] Failed to write topic to history file: {e}")
                    
                print(f"\n[System] Finished research on: '{current_topic}'")
                print("[System] Sleeping for 15 seconds to respect rate limits before starting the next research...")
                time.sleep(15)
                
        except KeyboardInterrupt:
            print("\n\n==================================================")
            print("[System] KeyboardInterrupt detected. Shutting down autonomously...")
            print(f"[System] Researched {topics_completed_session} new topics in this session.")
            print(f"[System] Total topics in history database: {len(past_topics)}")
            print("Goodbye!")
            print("==================================================")
            sys.exit(0)
    else:
        # Run single research task
        run_research(topic)

if __name__ == "__main__":
    main()
