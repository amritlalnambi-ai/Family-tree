# Kidav and Kidakkal family tree

A family tree app for the Kidav and Kidakkal family: five generations, husbands and wives, children, photos, dates of birth and death, professions, locations and blood groups, with a relation finder and an Excel report with a tree chart.

## What is in this repository

| Folder | What it is |
|---|---|
| `index.html` | The web app. Open it in any phone browser. This is the page GitHub Pages hosts. |
| `android-app/` | The same family tree as a Python (Kivy) Android app. |
| `data/family.json` | The family data (82 people) that the web app loads. |
| `data/Kidav-and-Kidakkal-family-tree.xlsx` | The same data as an Excel report, with a tree chart sheet. |
| `apps-script/Code.gs` | The Google Apps Script backend that reads and writes the family Google Sheet (password removed from this copy). |
| `google-sheet/` | Script that builds the Google Sheet / Excel template for collecting details. |
| `.github/workflows/build-apk.yml` | Builds the Android APK on GitHub's servers. |

## Put the web app online (GitHub Pages)

1. Open this repository on github.com and go to **Settings > Pages**.
2. Under **Build and deployment**, set **Source** to **Deploy from a branch**, branch **main**, folder **/ (root)**, then **Save**.
3. After a minute or two the site is live at `https://<your-user-name>.github.io/Family-tree/`.

On a phone, open that link in Chrome, tap the menu, then **Add to Home screen**.

The site is live for everyone: it reads and writes the family Google Sheet through the Apps Script backend. Anyone can view; adding, editing or deleting asks for the family password once on each phone. `data/family.json` is a backup copy of the data from 20 Dec 2026.

## Build the Android app

Open the **Actions** tab, choose **Build Android APK**, then **Run workflow**. When it finishes (about 30 minutes the first time), download **family-tree-apk** from the run's **Artifacts** section, unzip it and install the APK on the phone.

Or open `android-app/Build_family_tree_app.ipynb` in Google Colab and choose **Runtime > Run all**.
