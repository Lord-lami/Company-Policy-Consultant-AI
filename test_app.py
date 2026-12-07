import time, logging, csv

from app import process_policy_sections, ask_question

def test_model():
    """Test the model against questions in test_questions.csv."""
    process_policy_sections()

    results = []

    with open("test_questions.csv", "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            question_id = row["id"]
            question = row["question"]

            logging.info("Testing question %s", question_id)

            data = ask_question(question)

            if data.get("error"):
                print(f"Error during testing: {data["error"]}")
                return
            
            logging.debug(data)

            # Extract citation references
            citations = ";".join(
                f"{citation['doc_id']}#{citation['section']}"
                for citation in data.get("citations", [])
            )

            results.append({
                "id": question_id,
                "question": question,
                "answered": data["answered"],
                "answer": data["answer"],
                "citations": citations
            })

            logging.info("Question %s completed", question_id)
            time.sleep(2)

    # Write results to CSV
    with open("results.csv", "w", encoding="utf-8", newline="") as file:
        fieldnames = ["id", "question", "answered", "answer", "citations"]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    logging.info("Testing completed. Results saved to results.csv")

if __name__ == "__main__":
    test_model()
