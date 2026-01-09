# 🎨 NFT & Visual Voting Application

This application is a cloud-based web platform designed to rank a visual collection (NFTs, illustrations, or designs) through community-driven pairwise comparisons. User preferences are captured in real-time and synchronized with Google Sheets.

## 🚀 Features

- **Pairwise Comparison:** Users are presented with two random images and vote for "A", "B", "Both Good", or "Both Bad".
- **Google Sheets Integration:** All voting data and user registrations are securely stored in a centralized Google Sheets database.
- **Responsive Design:** Fully optimized for both desktop and mobile devices.
- **User Authentication:** Simple nickname-based entry for tracking unique user contributions.
- **Data Integrity Tools:** Includes a maintenance script to sync the database if images are removed from the repository.

## 📁 Project Structure

```text
├── .streamlit/             # Streamlit configuration and encrypted secrets
├── data/
│   └── database_manager.py # The engine connecting to Google Sheets API
├── images/                 # Folder containing images to be voted on
├── ui/
│   └── streamlit_app.py    # Main application interface and logic
├── requirements.txt        # Required Python libraries
└── cleanup_sheets.py       # (Utility) Script for data cleanup and local backup

```


## ⚖️ License & Copyright
All rights reserved. This project and its contents are protected under intellectual property laws.

# Artworks: 
All images within the images/ directory are the sole property of the creator. They may not be copied, reproduced, minted as NFTs, or used for any commercial purposes without explicit written consent.

# Software:
 The source code is provided for educational and portfolio purposes. Commercial redistribution of the code is prohibited.

# © 2026 [Uğur Taşdelen /Vote]. All Rights Reserved.
