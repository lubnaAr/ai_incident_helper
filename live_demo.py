# live_demo.py
from cleaning_agent import CleaningAgent
from extraction_agent import ExtractionAgent

def run_live():
    cleaner = CleaningAgent()
    extractor = ExtractionAgent()

    print("=== Incident Helper – Live Mode ===")
    print("Type an incident description and I'll extract:")
    print("- Perpetrators (who)")
    print("- Locations (where)")
    print("- Violations / incident type (what happened)")
    print("Type 'exit' on an empty line to quit.\n")

    report_id = 1

    while True:
        print(f"\n--- Incident #{report_id} ---")
        user_text = input("Description: ").strip()

        if user_text.lower() == "exit" or user_text == "":
            print("Exiting live mode.")
            break

        # 1) Clean
        clean_result = cleaner.clean(user_text)

        # 2) Extract with LLM
        case = extractor.extract(
            report_id=f"live_{report_id}",
            raw_text=user_text,
            cleaned_tokens=clean_result.tokens,
        )

        # 3) Pretty print results
        print("\nCleaned Summary")
        print("----------------")
        print(case.summary)

        print("\nEntities")
        print("--------")
        print("Perpetrators :", ", ".join(case.entities.get("perpetrators", [])) or "None")
        print("Locations    :", ", ".join(case.entities.get("locations", [])) or "None")
        print("Violations   :", ", ".join(case.entities.get("violations", [])) or "None")

        print("\nTags")
        print("----")
        print(", ".join(case.tags) or "None")

        report_id += 1


if __name__ == "__main__":
    run_live()