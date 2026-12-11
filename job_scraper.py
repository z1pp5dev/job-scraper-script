
import requests
import pandas as pd
from bs4 import BeautifulSoup
import sys



url = "https://remoteok.com/remote-programming-jobs?action=get_jobs&premium=0&regular=1" #Had to use a AJAX URL to connect properly
headers = {"User-Agent": "Mozilla/5.0"}
output_file = "Job_Listings.csv"



try:
    page = requests.get(url, headers=headers, timeout=4)
    page.raise_for_status()
except requests.exceptions.RequestException as e:
    print(f"Failed to connect: {e}")
    sys.exit(1)

soup = BeautifulSoup(page.text, "html.parser")
data = []

jobs_listed = soup.find("table", id="jobsboard") or soup

if jobs_listed is not None:

        job_rows = jobs_listed.find_all("tr", class_="job")

    
        if job_rows:
            print(f"Total job rows found: {len(job_rows)}") #Grab the amount of rows with {len}
            first_job = job_rows[0] 

            print("Job ID:", first_job.get("data-id", "N/A")) #Grab and print the data-id from the html data as that is the job id
            print("Company", first_job.get("data-company", "Unknown")) 
            print("Job Link", first_job.get("data-href", "N/A"))

            for job in job_rows:
                job_id = job.get("data-id", "N/A")
                company = job.get("data-company", "Unknown").strip()
                title_tag = job.find("h2")
                title = title_tag.get_text(strip=True) if title_tag is not None else "Unknown" 
                href = job.get("data-href", "N/A")
                listing_url = "https://remoteok.com" + href if href != "N/A" else "N/A"
                time_cell = job.find("td", class_="time")
                time_tag = time_cell.find("time") if time_cell is not None else None
                posted_time = time_tag.get("datetime", "N/A") if time_tag is not None else None
                
                data.append({"job_id": job_id, "company": company, "title": title, "listing_url": listing_url, "posted_time": posted_time})

            print(f"Collected {len(data)} records")
            df = pd.DataFrame(data)
            df.to_csv(output_file, index=False)
            print(f"Saved {len(df)} records to {output_file}")
        else:
            print("No job rows found inside jobsboard.")
else:
    print("No Jobs Listed")