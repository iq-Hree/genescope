# Publish GeneScope

GeneScope is already published:

- App: <https://genescope-dna.streamlit.app>
- Code: <https://github.com/iq-Hree/genescope>

To update both, commit your changes and run `git push`. Streamlit then updates the app by itself, usually within a few minutes.

If you changed `assets/helix.css` or `assets/helix.js`, also restart the app, because it reads those files only when it starts. At <https://share.streamlit.io>, open the menu beside the app and choose **Reboot**.

The steps below record how it was done, in case you need to do it again.

Do these steps in order. You need free GitHub and Streamlit accounts.

## 1. Check it locally

```powershell
.venv\Scripts\python -m pytest
```

Every test should pass.

## 2. Create the GitHub repository

On GitHub, choose **New repository**.

- Name: `genescope`
- Visibility: **Public**
- Leave the README, .gitignore and licence options off, because the project already has its own files.
- Description: `Educational DNA sequence analysis web app: composition, transcription, translation and ORF detection. Built with Python, Biopython and Streamlit.`
- Topics: `bioinformatics`, `biopython`, `streamlit`, `dna`, `computational-biology`, `python`

## 3. Upload the code

The project already has a local Git repository with a first commit. If you changed anything since, commit it:

```powershell
git add .
git status
git commit -m "Update project details"
```

In the status list, `.venv`, `.env` and `secrets.toml` must not appear. Then upload, using the address GitHub shows for your repository:

```powershell
git remote add origin https://github.com/YOUR-USERNAME/genescope.git
git push -u origin main
```

## 4. Deploy

1. Sign in at <https://share.streamlit.io> with GitHub.
2. Choose **Create app**, then deploy from GitHub.
3. Repository: `YOUR-USERNAME/genescope`. Branch: `main`. Main file: `app.py`.
4. In **Advanced settings**, choose the newest Python version offered. It must be 3.11 or newer.
5. Leave **Secrets** empty. This app does not need any.
6. Choose **Deploy**.

## 5. Check the public site

- Load the human insulin example. GC content should be 64.56%.
- Open the ORF tab. The longest ORF should be 110 amino acids in frame 1.
- On the landing page, drag the 3D model. If you see a still picture that does not turn, check that the `static` folder was uploaded.
- Download the PDF.
- Open the site on your phone.

Add the public link to the top of the README and to the GitHub "About" box.

## If something fails

- **ModuleNotFoundError:** check that `requirements.txt` is in the top folder of the repository.
- **A package will not install:** choose a different Python version. You may need to delete the app and deploy it again.
- **The site is asleep:** free apps pause when unused. Open the link and wake it before a demonstration.
- **Anything else:** open **Manage app** on the deployed page and read the last lines of the log.
