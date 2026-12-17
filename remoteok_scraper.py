
import csv
import re
import unicodedata

INPUT_FILE = "remote_jobs.csv"
OUTPUT_FILE = "remote_jobs.csv"


def clean_text(text):
    if not text:
        return ""

    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def clean_salary(salary):
    salary = clean_text(salary)

    # Remove dollar sign, currency symbols and emoji
    salary = re.sub(r"[^\w\s.,\-+/]", "", salary)

    return salary.strip()


def clean_url(url):
    url = clean_text(url)

    if url.startswith("https://remoteok.com/remote-jobs/"):
        return url

    return ""


def main():
    cleaned_jobs = []
    seen_jobs = set()

    duplicate_count = 0
    missing_count = 0
    invalid_urls = 0

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            title = clean_text(row.get("Title", ""))
            company = clean_text(row.get("Company", ""))
            location = clean_text(row.get("Location", ""))
            salary = clean_salary(row.get("Salary", ""))
            job_url = clean_url(row.get("Job URL", ""))

            if not title or not company:
                missing_count += 1
                continue

            if not job_url:
                invalid_urls += 1

            unique_key = (
                job_url.lower()
                if job_url
                else f"{title.lower()}_{company.lower()}"
            )

            if unique_key in seen_jobs:
                duplicate_count += 1
                continue

            seen_jobs.add(unique_key)

            cleaned_jobs.append({
                "Title": title,
                "Company": company,
                "Location": location,
                "Salary": salary,
                "Job URL": job_url
            })

    fieldnames = [
        "Title",
        "Company",
        "Location",
        "Salary",
        "Job URL"
    ]

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(cleaned_jobs)

    print("\nCSV Cleaning Completed!")
    print("----------------------")
    print("Total clean jobs:", len(cleaned_jobs))
    print("Duplicates removed:", duplicate_count)
    print("Missing title/company:", missing_count)
    print("Invalid URLs:", invalid_urls)
    print("Output file:", OUTPUT_FILE)


main()
