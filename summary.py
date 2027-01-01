#!/usr/bin/env python3

import pandas as pd
import shutil
from datetime import datetime
import numpy as np

APPLICATIONS_FILE = "job_applications.tsv"
APPLICATIONS_DF = pd.read_csv(APPLICATIONS_FILE, delimiter = "\t")

WINDOW_SIZE = shutil.get_terminal_size().columns

def count_entries(df, status):
    count = df["Status"].value_counts().get(status, 0)
    return count

def sankey_view():
    total_applications = len(APPLICATIONS_DF)
    
    applied_applications = count_entries(APPLICATIONS_DF, "applied")
    rejected_applications = count_entries(APPLICATIONS_DF, "rejected")
    hired_applications = count_entries(APPLICATIONS_DF, "hired")
    offer_applications = count_entries(APPLICATIONS_DF, "offer") + hired_applications
    interview_applications = count_entries(APPLICATIONS_DF, "interview") + hired_applications + offer_applications
    
    other_applications = total_applications - (applied_applications + rejected_applications + interview_applications + offer_applications + hired_applications)
    
    Date = datetime.today().strftime("%Y-%m-%d")
    today = APPLICATIONS_DF["Date"].value_counts().get(Date, 0)
    
    print(f"Total: {total_applications}\tOffer: {offer_applications}")
    print(f"Applied: {applied_applications}\tHired: {hired_applications}")
    print(f"Rejected: {rejected_applications}\tOther: {other_applications}")
    print(f"Interview: {interview_applications}\tApplications today: {today}")

def cover_letter():
    cover_letters = APPLICATIONS_DF["CL"].fillna("").str.strip()
    cl_yes = (~cover_letters.isin(["","-"])).sum() # ~ inverts the result (True -> False, False -> True)
    total = len(APPLICATIONS_DF)
    
    cl_yes_percent = cl_yes / total * 100 if total else 0
    
    size = WINDOW_SIZE - 2 - 7
    
    bar_size = int(size * cl_yes_percent / 100)
    bar = "\u25A0"*bar_size
    empty_size = size - bar_size
    empty = "\u25A1"*empty_size
    
    print(f"[{bar}{empty}] {cl_yes_percent:.2f}%")

def barplot():
    MONTH_NAMES = {
            "01": "Jan",
            "02": "Feb",
            "03": "Mar",
            "04": "Apr",
            "05": "May",
            "06": "Jun",
            "07": "Jul",
            "08": "Aug",
            "09": "Sep",
            "10": "Okt",
            "11": "Nov",
            "12": "Dec"
    }

    AXES = [
        [ 1, 2, 3, 4, 5],
        [ 2, 4, 6, 8,10],
        [ 1, 5,10,15,20],
        [10,20,30,40,50],
        [20,40,60,80,99],
    ]


    # Get data --
    unique_dates, counts = np.unique(
        APPLICATIONS_DF["Date"], return_counts = True
    )
    dates = pd.Series(unique_dates)

    # Get parameters --
    ''' column width = 4 chars, y axis = 3 chars '''
    plot_width = WINDOW_SIZE - 3
    col_width = 4
    num_cols = min(
        len(dates),
        plot_width // col_width
    )


    # Header line with months --
    selected_dates = dates[-num_cols:]
    month_string = "--+-"

    last_month = selected_dates.iloc[0].split("-")[1] if len(selected_dates) else None
    month_count = 0
    for _, value in selected_dates.items():
        this_month = value.split("-")[1]
        if last_month == this_month:
            month_count += 1
        else:
            month_string = month_string[:-1] + "|"
            
            space = 4 * month_count
            start = int(len(month_string) - space + space / 2 - 2)
            end = start + 3
            
            month_string = month_string[:start] + MONTH_NAMES[last_month] + month_string[end:]
            month_count = 1
            
        month_string += "----"
        last_month = this_month

    month_string = month_string[:-1] + "|"
    space = 4 * month_count
    start = int(len(month_string) - space + space / 2 - 2)
    end = start + 3
    month_string = month_string[:start] + MONTH_NAMES[last_month] + month_string[end:]


    # Select y-axis --
    counts = counts[-num_cols:]
    maximum = max(counts)
    
    thresholds = next(
        (axis for axis in AXES if maximum <= axis[-1]),
        AXES[-1]
    )
    y_labels = [f"{threshold:2}" for threshold in thresholds] + ["  "]



    # Create barplot rows --
    cols = []
    for value in counts:
        height = sum(value >= step for step in thresholds)
        
        cells = (
            ["  \u2588 "] * height
            + [f" {value:2} "]
            + ["    "] * (len(thresholds) - height)
        )
        
        cols.append(cells)
    rows = list(zip(*cols))



    # Footer row with days --
    days_string = "  | " + " ".join(f"{day[-2:]}." for day in selected_dates) + " "


    # Print barplot --
    print(month_string)
    for label, row in zip(reversed(y_labels), reversed(rows)):
        print(f"{label}|{''.join(row)} ")
    print("--+" + "-"*(col_width*len(cols)) + "-")
    print(days_string)


# 
BOLD = "\033[1m"
UNDERLINE = "\033[4m"
RESET = "\033[0m"

print()
print(f"{BOLD}{UNDERLINE}Overview{RESET}")
sankey_view()
print()
print(f"{BOLD}{UNDERLINE}Cover Letter Usage{RESET}")
cover_letter()
print()
print(f"{BOLD}{UNDERLINE}Applications per Day{RESET}")
print()
barplot()
print()