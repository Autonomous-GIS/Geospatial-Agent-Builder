import shutil,os
for p in ['geckodriver','firefox','firefox-esr','google-chrome','chromium-browser']: print(p,shutil.which(p))