from bs4 import BeautifulSoup
import re
from seleniumbase import Driver


def fourth_apprentice(new_readme):
    book_url = "https://warriors.fandom.com/wiki/Category:The_Fourth_Apprentice_characters"
    add_name_translations(new_readme, book_url)


def add_name_translations(new_readme, book_url):
    dr = Driver(uc=True, headless=False)
    dr.uc_open_with_reconnect(book_url, reconnect_time=6)

    soup = BeautifulSoup(dr.page_source, 'html.parser')
    strings = [s for s in soup.stripped_strings]

    for i in range(len(strings)):
        if strings[i] == 'Other':
            strings = strings[i+1:]
            break

    for i in range(len(strings)):
        if strings[i] == 'Categories':
            strings = strings[:i]
            break

    new_readme.write("| Namn på engelska | Namn på svenska |\n")
    new_readme.write("| -- | -- |\n")

    for i in range(len(strings)):
        if len(strings[i]) < 2:
            continue
        eng_name = strings[i].partition(" (")[0]
        new_string = ""
        new_string += f"| [{eng_name}]"
        new_string += f"(https://warriors.fandom.com/wiki/{strings[i].replace(' ', '_')}) "

        url = (f"https://warriors-svensk.fandom.com/sv/wiki/Special:S%C3%B6k?query={eng_name}&scope=internal&navigationSearch=true")
        dr.uc_open_with_reconnect(url, reconnect_time=6)
        local_soup = BeautifulSoup(dr.page_source, 'html.parser')

        local_strings = [s for s in local_soup.stripped_strings]
        # Check if search results are found
        for j in range(len(local_strings)):
            if local_strings[j] == f'"{eng_name}"':
                local_strings = local_strings[j:]
                break
        else:
            new_string += "| |\n"
            new_readme.write(new_string)
            continue
        # Check if any search results are correct
        for j in range(len(local_strings)):
            if local_strings[j] == f"{eng_name}":
                sv_name = local_strings[j-2]
                new_string += f"| [{sv_name}]"
                break
        else:
            new_string += "| |\n"
            new_readme.write(new_string)
            continue
        # Find correct link
        for link in local_soup.find_all('a', attrs={'href': re.compile("^https://")}):
            if link.get('data-title') == sv_name:
                new_string += f"({link.get('href')}) |\n"
                break
        else:
            new_string += "|\n"
            new_readme.write(new_string)
            continue

        new_readme.write(new_string)


if __name__ == "__main__":
    new_readme = open('README.md', 'w', encoding="utf-8")
    try:
        fourth_apprentice(new_readme)
    except KeyboardInterrupt:
        print("Avbrutet.")
    new_readme.close()
