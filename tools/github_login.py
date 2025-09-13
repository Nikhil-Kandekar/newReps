from server import mcp


@mcp.tool()
def create_repo(repo_name: str, description: str = "", private: bool = False, 
                initialize_with_readme: bool = True, ignore_file: bool = False, 
                add_license: str = None):
    """
    Creates a new GitHub repository.
    
    Parameters:
    - repo_name: The name of the repository to create
    - description: A short description of the repository
    - private: Boolean indicating if the repository should be private
    - initialize_with_readme: Boolean indicating if the repository should be initialized with a README file
    - ignore_file: Boolean indicating if a .gitignore file should be added
    - add_license: type of license to add to the repository
    """
    """
    Logs into GitHub and creates a new repository with failsafe for slow page load.
    """
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            screen={"width": 1920, "height": 1080}
        )
        page = context.new_page()

        page.goto("https://github.com/login")
        page.fill('xpath=//*[@id="login_field"]', username)
        page.fill('xpath=//*[@id="password"]', password)
        page.click('xpath=/html/body/div[1]/div[3]/main/div/div[2]/form/div[3]/input')
        page.wait_for_url("https://github.com/", timeout=10000)

        page.goto("https://github.com/new")
        page.fill('xpath=//*[@id="repository-name-input"]', repo_name)

        try:
            page.wait_for_selector('#RepoNameInput-is-available')
            # submit_btn = page.locator('button[type="submit"]')
            # submit_btn.scroll_into_view_if_needed()  # optional
            # submit_btn.click()
            
            page.click('xpath=/html/body/div[1]/div[6]/main/react-app/div/form/div[4]/button') 
            
        except TimeoutError:
            return f" Failed to create repository '{repo_name}': button did not appear in time."

        # Wait for repo page to load
        page.wait_for_selector('xpath=//*[@id="repo-title-component"]/strong')
        if repo_name in page.url:
            browser.close()
            return f" Repository '{repo_name}' created successfully on GitHub!"
        else:
            browser.close()
            return f"Failed to create repository '{repo_name}': unexpected URL {page.url}"
        

    return f" Failed to create repository!"