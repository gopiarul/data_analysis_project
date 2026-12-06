# Deployment steps

## GitHub
```
cd Full_Project_Runnable
git init
git add .
git commit -m "Freshworks company intelligence dashboard"
git branch -M main
git remote add origin https://github.com/<your-username>/freshworks-intel.git
git push -u origin main
```

## Vercel
1. vercel.com -> sign in with GitHub -> Add New Project -> pick the repo
2. Root Directory: `website`, Framework: Other
3. Deploy -> copy the live link

## Netlify (alternative)
Pick the repo; netlify.toml publishes the `website` folder.

## Before submitting
- Run the scraper once and record it
- Paste live URL, GitHub link and demo link into Submission_Explanation.docx
- Add your Power BI .pbix and screenshots
