# Apps of the [Chair of Energy Systems and Energy Economics](https://www.ee.ruhr-uni-bochum.de/index.html.en)

A collection of [streamlit](https://streamlit.io/) apps for the purposes of teaching and science communication.

It is currently hosted [here](https://apps.ee.rub.de/).

## Setup

1) Clone this repo and open it in vscode: 
    * `git clone --recursive https://gitlab.ruhr-uni-bochum.de/ee/chair_apps.git`
    * code `chair_apps`
2) Install [uv](https://github.com/astral-sh/uv)
3) Create a virtual environment: `uv venv .apps`
4) Activate the environment: `source .apps/bin/activate`
5) Install dependencies: `uv pip install -r requirements.txt`
6) Run the app: `uv run streamlit run Home.py`

Note: the migration to `uv` increases the speed of setup and testing significantly. However, certain non-python packages, e.g. `glpk` may have to be installed seperately now.

## Adding a page

Adding a page is rather easy. The required steps are as follows.

1) Add the repository that you want to share as a [submodule](https://git-scm.com/book/en/v2/Git-Tools-Submodules) to this repo. 
    * If your repository doesn't contain a streamlit app, create one.
2) Ensure that your app is wrapped inside a single `run()` function.
3) Add a page in the [pages](https://gitlab.ruhr-uni-bochum.de/ee/chair_apps/-/tree/main/pages?ref_type=heads) folder, which imports and executes this function. The existing pages may be used as inspiration.

Note: an app must not call `st.navigation`, since that replaces the navigation of the whole collection. Apps with several sub pages need their own navigation, see `submodules/mcda_seminar/nav.py`.

## Tests

Unit tests have not been developed everywhere. 

Integration tests are in place, that ensure each page loads without error. They run upon merge request. However, they only assure the initial loading of a page and do not mimic interaction with UI elements. 



