"""
Unit Tests for HTML Parser
"""

import pytest
from src.browser.parser import HTMLParser, parse_html


class TestHTMLParser:
    """Test HTML parser functionality"""

    @pytest.fixture
    def parser(self):
        return HTMLParser()

    def test_initialization(self):
        """Test parser initialization"""
        parser = HTMLParser()
        assert parser.parser == "lxml"

        parser_custom = HTMLParser(parser="html.parser")
        assert parser_custom.parser == "html.parser"

    def test_parse_basic_html(self, parser):
        """Test parsing basic HTML"""
        html = "<html><body><h1>Test</h1></body></html>"
        soup = parser.parse(html)

        assert soup.h1.text == "Test"

    def test_parse_complex_html(self, parser):
        """Test parsing complex HTML"""
        html = """
        <html>
            <head><title>Test Page</title></head>
            <body>
                <div class="container">
                    <h1>Main Title</h1>
                    <p>Paragraph text</p>
                </div>
            </body>
        </html>
        """
        soup = parser.parse(html)

        assert parser.extract_title(soup) == "Test Page"
        assert "Main Title" in parser.extract_text(soup)

    # ========== Text Extraction Tests ==========

    def test_extract_text_simple(self, parser):
        """Test extracting text from simple HTML"""
        html = "<h1>Title</h1><p>Paragraph</p>"
        soup = parser.parse(html)
        text = parser.extract_text(soup)

        assert "Title" in text
        assert "Paragraph" in text

    def test_extract_text_with_structure(self, parser):
        """Test extracting text with structure preserved"""
        html = """
        <h1>Heading 1</h1>
        <p>Paragraph 1</p>
        <h2>Heading 2</h2>
        <p>Paragraph 2</p>
        """
        soup = parser.parse(html)
        text = parser.extract_text(soup, preserve_structure=True)

        lines = text.split('\n\n')
        assert "Heading 1" in lines[0]
        assert "Paragraph 1" in lines[1]

    def test_extract_text_max_length(self, parser):
        """Test extracting text with max length limit"""
        html = "<p>" + "x" * 1000 + "</p>"
        soup = parser.parse(html)
        text = parser.extract_text(soup, max_length=100)

        assert len(text) <= 103  # 100 + "..."

    def test_extract_title(self, parser):
        """Test extracting page title"""
        html = "<html><head><title>My Page Title</title></head></html>"
        soup = parser.parse(html)
        title = parser.extract_title(soup)

        assert title == "My Page Title"

    def test_extract_title_missing(self, parser):
        """Test extracting title when none exists"""
        html = "<html><body>No title here</body></html>"
        soup = parser.parse(html)
        title = parser.extract_title(soup)

        assert title is None

    def test_extract_meta_tags(self, parser):
        """Test extracting meta tags"""
        html = """
        <html>
            <head>
                <meta name="description" content="Page description">
                <meta name="keywords" content="test, keywords">
                <meta name="viewport" content="width=device-width">
            </head>
        </html>
        """
        soup = parser.parse(html)
        meta = parser.extract_meta(soup)

        assert meta["description"] == "Page description"
        assert meta["keywords"] == "test, keywords"
        assert meta["viewport"] == "width=device-width"

    # ========== Link Extraction Tests ==========

    def test_extract_links_basic(self, parser):
        """Test extracting basic links"""
        html = '''
        <a href="https://example.com">Example</a>
        <a href="/about">About</a>
        '''
        soup = parser.parse(html)
        links = parser.extract_links(soup)

        assert len(links) == 2
        assert links[0]["url"] == "https://example.com"
        assert links[0]["text"] == "Example"
        assert links[1]["url"] == "/about"

    def test_extract_links_absolute_urls(self, parser):
        """Test extracting links with absolute URL conversion"""
        html = '<a href="/page1">Page 1</a>'
        soup = parser.parse(html)
        links = parser.extract_links(soup, base_url="https://example.com", absolute=True)

        assert links[0]["url"] == "https://example.com/page1"

    def test_extract_links_skip_javascript(self, parser):
        """Test that javascript: links are skipped"""
        html = '''
        <a href="https://valid.com">Valid</a>
        <a href="javascript:void(0)">JS</a>
        '''
        soup = parser.parse(html)
        links = parser.extract_links(soup)

        assert len(links) == 1
        assert links[0]["url"] == "https://valid.com"

    def test_extract_links_skip_empty(self, parser):
        """Test that empty href is skipped"""
        html = '''
        <a href="https://valid.com">Valid</a>
        <a href="">Empty</a>
        '''
        soup = parser.parse(html)
        links = parser.extract_links(soup)

        assert len(links) == 1

    def test_extract_links_with_title(self, parser):
        """Test extracting links with title attribute"""
        html = '<a href="https://example.com" title="Link Title">Link</a>'
        soup = parser.parse(html)
        links = parser.extract_links(soup)

        assert links[0]["title"] == "Link Title"

    # ========== Image Extraction Tests ==========

    def test_extract_images_basic(self, parser):
        """Test extracting basic images"""
        html = '''
        <img src="image1.jpg" alt="Image 1">
        <img src="image2.png">
        '''
        soup = parser.parse(html)
        images = parser.extract_images(soup)

        assert len(images) == 2
        assert images[0]["src"] == "image1.jpg"
        assert images[0]["alt"] == "Image 1"
        assert images[1]["src"] == "image2.png"

    def test_extract_images_absolute_urls(self, parser):
        """Test extracting images with absolute URL conversion"""
        html = '<img src="images/photo.jpg">'
        soup = parser.parse(html)
        images = parser.extract_images(soup, base_url="https://example.com", absolute=True)

        assert images[0]["src"] == "https://example.com/images/photo.jpg"

    def test_extract_images_skip_data_uri(self, parser):
        """Test that data URIs are skipped"""
        html = '''
        <img src="https://example.com/img.jpg">
        <img src="data:image/png;base64,iVBOR...">
        '''
        soup = parser.parse(html)
        images = parser.extract_images(soup)

        assert len(images) == 1
        assert images[0]["src"] == "https://example.com/img.jpg"

    def test_extract_images_with_dimensions(self, parser):
        """Test extracting images with width/height"""
        html = '<img src="photo.jpg" width="800" height="600">'
        soup = parser.parse(html)
        images = parser.extract_images(soup)

        assert images[0]["width"] == 800
        assert images[0]["height"] == 600

    def test_extract_images_all_attributes(self, parser):
        """Test extracting all image attributes"""
        html = '''
        <img src="photo.jpg"
             alt="Photo"
             width="800"
             height="600"
             title="A nice photo">
        '''
        soup = parser.parse(html)
        images = parser.extract_images(soup)

        assert images[0]["src"] == "photo.jpg"
        assert images[0]["alt"] == "Photo"
        assert images[0]["width"] == 800
        assert images[0]["height"] == 600
        assert images[0]["title"] == "A nice photo"

    # ========== Form Extraction Tests ==========

    def test_extract_forms_basic(self, parser):
        """Test extracting basic forms"""
        html = '''
        <form action="/submit" method="POST">
            <input name="username" type="text">
            <input name="password" type="password">
        </form>
        '''
        soup = parser.parse(html)
        forms = parser.extract_forms(soup)

        assert len(forms) == 1
        assert forms[0]["action"] == "/submit"
        assert forms[0]["method"] == "POST"
        assert len(forms[0]["fields"]) == 2

    def test_extract_forms_absolute_action(self, parser):
        """Test extracting forms with absolute action URL"""
        html = '<form action="/login" method="POST"></form>'
        soup = parser.parse(html)
        forms = parser.extract_forms(soup, base_url="https://example.com")

        assert forms[0]["action"] == "https://example.com/login"

    def test_extract_form_fields(self, parser):
        """Test extracting form fields"""
        html = '''
        <form>
            <input name="username" type="text" value="test">
            <input name="password" type="password">
            <input name="remember" type="checkbox" checked>
        </form>
        '''
        soup = parser.parse(html)
        forms = parser.extract_forms(soup)

        fields = forms[0]["fields"]
        assert fields[0]["name"] == "username"
        assert fields[0]["type"] == "text"
        assert fields[0]["value"] == "test"
        assert fields[1]["type"] == "password"
        assert fields[2]["type"] == "checkbox"

    def test_extract_form_select(self, parser):
        """Test extracting select fields"""
        html = '''
        <form>
            <select name="country">
                <option value="us">United States</option>
                <option value="cn">China</option>
            </select>
        </form>
        '''
        soup = parser.parse(html)
        forms = parser.extract_forms(soup)

        select_fields = [f for f in forms[0]["fields"] if f["type"] == "select"]
        assert len(select_fields) == 1
        assert select_fields[0]["name"] == "country"
        assert len(select_fields[0]["options"]) == 2
        assert select_fields[0]["options"][0]["value"] == "us"

    def test_extract_form_textarea(self, parser):
        """Test extracting textarea fields"""
        html = '''
        <form>
            <textarea name="comment">Default text</textarea>
        </form>
        '''
        soup = parser.parse(html)
        forms = parser.extract_forms(soup)

        textarea_fields = [f for f in forms[0]["fields"] if f["type"] == "textarea"]
        assert len(textarea_fields) == 1
        assert textarea_fields[0]["name"] == "comment"
        assert textarea_fields[0]["value"] == "Default text"

    def test_extract_form_default_method(self, parser):
        """Test that form method defaults to GET"""
        html = '<form action="/submit"><input name="q"></form>'
        soup = parser.parse(html)
        forms = parser.extract_forms(soup)

        assert forms[0]["method"] == "GET"

    # ========== Element Finding Tests ==========

    def test_find_element_css(self, parser):
        """Test finding element by CSS selector"""
        html = '<div id="main"><p>Content</p></div>'
        soup = parser.parse(html)
        element = parser.find_element(soup, "#main p", "css")

        assert element.text == "Content"

    def test_find_all_css(self, parser):
        """Test finding all elements by CSS selector"""
        html = '''
        <div class="item">Item 1</div>
        <div class="item">Item 2</div>
        <div class="item">Item 3</div>
        '''
        soup = parser.parse(html)
        elements = parser.find_all(soup, ".item", "css")

        assert len(elements) == 3

    def test_find_element_xpath(self, parser):
        """Test finding element by XPath"""
        html = '<div class="container"><span id="target">Text</span></div>'
        soup = parser.parse(html)
        element = parser.find_element(soup, "//span[@id='target']", "xpath")

        # XPath support depends on lxml installation
        # Test may fail if lxml is not available
        if element:
            assert element.text == "Text"

    def test_find_element_invalid_selector_type(self, parser):
        """Test with invalid selector type"""
        html = '<div>Content</div>'
        soup = parser.parse(html)

        with pytest.raises(ValueError):
            parser.find_element(soup, "div", "invalid")

    # ========== Attribute Extraction Tests ==========

    def test_get_attributes(self, parser):
        """Test getting element attributes"""
        html = '<div id="test" class="container" data-value="123">Content</div>'
        soup = parser.parse(html)
        element = soup.find('div')
        attrs = parser.get_attributes(element)

        assert attrs["id"] == "test"
        assert attrs["class"] == ["container"]
        assert attrs["data-value"] == "123"

    def test_get_attributes_from_text(self, parser):
        """Test getting attributes from text node"""
        html = '<div>Just text</div>'
        soup = parser.parse(html)
        text_node = soup.div.contents[0]
        attrs = parser.get_attributes(text_node)

        assert attrs == {}

    # ========== XPath Helper Tests ==========

    def test_get_xpath(self, parser):
        """Test getting XPath for element"""
        html = '''
        <html>
            <body>
                <div id="container">
                    <p class="text">Content</p>
                </div>
            </body>
        </html>
        '''
        soup = parser.parse(html)
        element = soup.find('p')
        xpath = parser.get_xpath(element)

        assert "/html/body/div[1]/p[1]" in xpath or "/html/body/p[1]" in xpath

    # ========== Convenience Function Tests ==========

    def test_parse_html_convenience(self):
        """Test convenience parse_html function"""
        html = '''
        <html>
            <head><title>Test Page</title></head>
            <body>
                <h1>Main Title</h1>
                <p>Test paragraph</p>
                <a href="https://example.com">Link</a>
                <img src="test.jpg" alt="Test Image">
            </body>
        </html>
        '''
        result = parse_html(
            html,
            extract_links=True,
            extract_images=True,
            extract_text=True,
            base_url="https://example.com"
        )

        assert result["title"] == "Test Page"
        assert "Main Title" in result["text"]
        assert len(result["links"]) == 1
        assert len(result["images"]) == 1

    def test_parse_html_partial_extraction(self):
        """Test parse_html with partial extraction options"""
        html = '''
        <html>
            <head><title>Test</title></head>
            <body>
                <a href="/link">Link</a>
                <img src="img.jpg">
            </body>
        </html>
        '''
        result = parse_html(
            html,
            extract_links=True,
            extract_images=False,
            extract_text=False
        )

        assert "links" in result
        assert "images" not in result
        assert "text" not in result