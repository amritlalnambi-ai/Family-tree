Kidav and Kidakkal family tree - Android app in Python (Kivy)

Files
  main.py            the app screens
  familydata.py      storage, generations, relation finder, reports
  buildozer.spec     Android build settings
  Build_family_tree_app.ipynb   one-click build in Google Colab
  .github/workflows/build-apk.yml   optional automatic build on GitHub

Easiest way to get the APK (Google Colab, free, runs in the browser)
  1. Open https://colab.research.google.com on a computer and sign in with Google.
  2. File > Upload notebook > choose Build_family_tree_app.ipynb.
  3. Runtime > Run all. Wait 20 to 40 minutes.
  4. The APK downloads at the end. Send it to your phone and tap it to install.
     Android will ask to allow "Install unknown apps" for WhatsApp or Files: allow it.

Other way (GitHub)
  Make a new repository, upload all these files keeping the .github folder,
  open the Actions tab, run "Build Android APK", and download the APK
  from the finished run's Artifacts section.

Try it on a computer first
  pip install kivy
  python main.py

How the data works
  The family is saved on each phone. To pass it on, open More > Share backup and
  send it on WhatsApp; the other person copies the text and uses More > Restore backup.
