import sys

import requests
from bs4 import BeautifulSoup


class Translator:
    def __init__(self):
        self.lang_from = None
        self.lang_to = None
        self.word = None
        self.html = None
        self.multi = False
        self.found_translation = False
        self.output_str = ""
        self.word_list = []
        self.examples = []
        self.languages = {
            1: "German",
            2: "English",
            3: "Spanish",
            4: "French",
            5: "Japanese",
            6: "Dutch",
            7: "Polish",
            8: "Portuguese",
            9: "Romanian",
            10: "Russian"
        }

    def ui_query(self):
        print("Hello, welcome to the translator. Translator supports:")
        for key in self.languages:
            print(str(key) + ".", self.languages[key])
        print("Type the number of your language:")
        self.lang_from = int(input())
        print("Type the number of a language you want to translate to or '0' to translate to all languages:")
        self.lang_to = int(input())
        print("Type the word you want to translate:")
        self.word = input()
        self.workflow()

    def cla_query(self):
        lang_from_name = sys.argv[1]
        lang_to_name = sys.argv[2]
        self.lang_from = None
        self.lang_to = None
        for int_lang, lang in self.languages.items():
            if lang.lower() == lang_from_name:
                self.lang_from = int_lang
            if lang.lower() == lang_to_name:
                self.lang_to = int_lang
        if lang_to_name == "all":
            self.lang_to = 0
        self.word = sys.argv[3]
        if self.lang_from is None:
            print(f"Sorry, the program doesn't support {lang_from_name}")
            sys.exit()
        if self.lang_to is None:
            print(f"Sorry, the program doesn't support {lang_to_name}")
            sys.exit()
        self.workflow()

    def workflow(self):
        file = open(self.word + ".txt", "a", encoding="utf8")
        if self.lang_to == 0:
            self.multi = True
            # multiple languages
            for lang in self.languages:
                if lang != self.lang_from:
                    self.lang_to = lang
                    self.get_html_response()
                    self.parse_html()
                    self.output()
                    self.output_str += "\n"
        else:
            self.multi = False
            self.get_html_response()
            self.parse_html()
            self.output()

        if self.found_translation:
            print(self.output_str)
            file.write(self.output_str + "\n")
        else:
            print(f"Sorry, unable to find {self.word}")
            file.write(f"Sorry, unable to find {self.word}")
        file.close()

    def get_html_response(self):
        headers = {'User-Agent': 'Mozilla/5.0 AppleWebKit/537.36 Chrome/93.0.4577.82 Safari/537.36'}
        url = "https://www.linguee.com/"
        url += self.languages[self.lang_from].lower() + "-" + self.languages[self.lang_to].lower()
        url += "/search?source=" + self.languages[self.lang_from].lower() + "&query=" + self.word
        response = requests.get(url, headers=headers)
        # print(response.status_code, response.reason, "\n")
        if response.status_code != 200:
            print("Something wrong with your internet connection")
            sys.exit()
        self.html = response.content
        # print(url)

    def parse_html(self):
        soup = BeautifulSoup(self.html, 'html.parser')
        self.word_list = []
        self.examples = []
        # get translation as list
        for h3 in soup.select("h3.translation_desc"):
            trans_tag = h3.select_one("span.tag_trans a.dictLink")
            if trans_tag:
                self.word_list.append(trans_tag.text.strip())

        # Get examples from both exact and inexact matches
        for example_div in soup.select("div.example.line"):
            src = example_div.select_one("span.tag_s")
            tgt = example_div.select_one("span.tag_t")
            if src and tgt:
                self.examples.append(src.text.strip())
                self.examples.append(tgt.text.strip())

        # Inexact examples (phrases)
        inexact = soup.select_one("div.example_lines.inexact")
        if inexact:
            for lemma in inexact.select("div.lemma"):
                lemma_tag = lemma.select_one("span.tag_lemma a.dictLink")
                lemma_text = lemma_tag.text.strip() if lemma_tag else None
                trans_tag = lemma.select_one("span.tag_trans a.dictLink")
                trans_text = trans_tag.text.strip() if trans_tag else None
                if lemma_text and trans_text:
                    self.examples.append(lemma_text)
                    self.examples.append(trans_text)

    def output(self, num=1):
        out_str = ""
        # print()
        out_str += self.languages[self.lang_to] + " Translations:\n"
        if self.word_list:
            self.found_translation = True
            # print(self.languages[self.lang_to] + " Translations:")
            for count, word in enumerate(self.word_list, 1):
                # print(word.strip())
                out_str += word.strip() + "\n"
                if count >= num:
                    break
        else:
            # print("No translation found")
            out_str += "No translation found\n"
        # print()
        out_str += "\n"
        out_str += self.languages[self.lang_to] + " Example:\n"
        if self.examples:
            # print(self.languages[self.lang_to] + " Example:")
            for count, example in enumerate(self.examples, 1):
                # print(example.strip())
                out_str += example.strip() + "\n"
                if count >= 2 * num:
                    break
                if count % 2 == 0:
                    # print()
                    out_str += "\n"
        else:
            # print("No example found")
            out_str += "No example found\n"

        self.output_str += out_str


def main():
    translator = Translator()
    # translator.ui_query()
    translator.cla_query()


if __name__ == "__main__":
    main()

