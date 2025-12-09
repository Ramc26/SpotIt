# SpotIt

### *Because `"it looks the same to me"` is not a valid bug report.*

![SpotIt Logo](Logos/SpotIt_1.png)

-----

### 🤯 The Problem

We've all been there. It’s 2 AM. You are staring at two API responses.

**Left side:** `{"status": "success", "id": 123}`
**Right side:** `{"status": "Success", "id": 123}`

Your automated test is failing. Your eyes are bleeding. You are manually checking character by character, wondering if you’ve forgotten how to read English. You try standard diff tools, but they just scream **"LINE 1 CHANGED"** without telling you *what* changed, or they can only compare two things at once when you need to compare Prod, Staging, and Dev simultaneously.

### 🚀 The Solution

Enter **SpotIt**.

Inspired by the legendary `text-compare.com`, we took that concept and gave it superpowers. We built the tool we actually wanted to use—something that understands that developers deal with messy JSON, case-sensitivity issues, and multiple environments at the same time.

### ✨ Features (Why you'll love it)

* **1-to-Many Comparison:** Stop opening 4 tabs. Compare your **Golden Master** reference against up to **4 Actual responses** simultaneously.
* **The "Messy JSON" Fixer:** Paste that ugly, one-line, minified JSON blob. Hit the **✨ Prettify** button. Boom. Perfectly indented, sorted, and readable.
* **Sanity Filters:** "Status: OK" vs "Status: ok"? Toggle **Ignore Case** or **Ignore Punctuation** to filter out the noise and focus on the logic errors.
* **Precision Highlighting:** We don't just highlight the line; we highlight the specific *word* or *character* that betrayed you.
* **Sync-Scroll Magic:** Scroll one column, and they all move in perfect harmony. It’s oddly satisfying.
* **Scorecards:** We give you a **Similarity %** and a **Diff Count** for every column. Green means good, Red means you have work to do.

### 🥊 Why SpotIt hits different?

Most diff tools are stuck in the 90s.

* **Standard Tools:** Compare File A vs File B.
* **SpotIt:** Compares File A vs [File B, File C, File D, File E].

* **Standard Tools:** Mark everything as a mismatch if a comma is missing.
* **SpotIt:** Lets you toggle "Ignore Punctuation" so you can sleep at night.

### 🔮 The Future

Right now, we are the kings of Text and JSON. But we aren't stopping there.
Coming soon to a browser near you:

* YAML Validation & Diff
* CSV Row-by-Row Analysis
* XML Tree Comparison

### 🌐 Live Demo

Stop debugging in your head. Start Spotting.

👉 **[Use SpotIt Now](https://spotit.streamlit.app)**