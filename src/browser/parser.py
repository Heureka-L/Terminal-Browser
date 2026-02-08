"""
HTML Parser Module
HTML parsing using BeautifulSoup4 and lxml with support for:
- Link extraction
- Image extraction
- Form extraction
- Text extraction
- XPath and CSS selector support
"""

from typing import List, Dict, Any, Optional, Union
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
from bs4.element import Tag, NavigableString
from lxml import html as lxml_html, etree


class HTMLParser:
    """
    HTML parser with extraction capabilities
    """

    def __init__(self, parser: str = "lxml"):
        """
        Initialize HTML parser

        Args:
            parser: Parser backend ('lxml', 'html.parser', 'html5lib')
                   Default is 'lxml' for speed and XPath support
        """
        self.parser = parser

    def parse(self, html_content: str) -> BeautifulSoup:
        """
        Parse HTML content into BeautifulSoup object

        Args:
            html_content: HTML string

        Returns:
            BeautifulSoup object
        """
        return BeautifulSoup(html_content, self.parser)

    # ========== Text Extraction ==========

    def extract_text(
        self,
        soup: BeautifulSoup,
        preserve_structure: bool = False,
        max_length: Optional[int] = None
    ) -> str:
        """
        Extract plain text from HTML

        Args:
            soup: BeautifulSoup object
            preserve_structure: If True, preserve line breaks and structure
            max_length: Maximum length of text to return

        Returns:
            Extracted plain text
        """
        if preserve_structure:
            # Get text with structure
            elements = []
            for element in soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'br']):
                text = element.get_text(strip=True)
                if text:
                    elements.append(text)
            text = '\n\n'.join(elements)
        else:
            # Get all text
            text = soup.get_text(separator=' ', strip=True)

        if max_length and len(text) > max_length:
            text = text[:max_length] + "..."

        return text

    def extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """
        Extract page title

        Args:
            soup: BeautifulSoup object

        Returns:
            Page title or None
        """
        title_tag = soup.find('title')
        return title_tag.get_text(strip=True) if title_tag else None

    def extract_meta(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """
        Extract meta tags (description, keywords, viewport, etc.)

        Args:
            soup: BeautifulSoup object

        Returns:
            Dictionary of meta tag values
        """
        meta_tags = soup.find_all('meta')
        meta_data = {}

        for tag in meta_tags:
            name = tag.get('name') or tag.get('property')
            content = tag.get('content')

            if name and content:
                meta_data[name] = content

        return meta_data

    # ========== Link Extraction ==========

    def extract_links(
        self,
        soup: BeautifulSoup,
        base_url: Optional[str] = None,
        absolute: bool = True
    ) -> List[Dict[str, str]]:
        """
        Extract all links from HTML

        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative links
            absolute: If True, convert to absolute URLs

        Returns:
            List of link dictionaries with url, text, title
        """
        links = []

        for a_tag in soup.find_all('a', href=True):
            url = a_tag['href'].strip()

            # Skip empty or javascript links
            if not url or url.startswith('javascript:') or url.startswith('#'):
                continue

            # Convert to absolute URL
            if absolute and base_url:
                url = urljoin(base_url, url)

            # Get link text
            text = a_tag.get_text(strip=True)

            # Get link title
            title = a_tag.get('title', '')

            links.append({
                'url': url,
                'text': text,
                'title': title,
            })

        return links

    # ========== Image Extraction ==========

    def extract_images(
        self,
        soup: BeautifulSoup,
        base_url: Optional[str] = None,
        absolute: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Extract all images from HTML

        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative URLs
            absolute: If True, convert to absolute URLs

        Returns:
            List of image dictionaries with src, alt, width, height
        """
        images = []

        for img_tag in soup.find_all('img'):
            src = img_tag.get('src')

            if not src or src.startswith('data:'):
                continue  # Skip data URIs

            # Convert to absolute URL
            if absolute and base_url:
                src = urljoin(base_url, src)

            # Get image attributes
            info = {
                'src': src,
                'alt': img_tag.get('alt', ''),
                'width': int(img_tag.get('width', 0)) if img_tag.get('width') else None,
                'height': int(img_tag.get('height', 0)) if img_tag.get('height') else None,
                'title': img_tag.get('title', ''),
            }

            # Remove None values
            info = {k: v for k, v in info.items() if v is not None}

            images.append(info)

        return images

    # ========== Form Extraction ==========

    def extract_forms(
        self,
        soup: BeautifulSoup,
        base_url: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Extract all forms from HTML

        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving action URLs

        Returns:
            List of form dictionaries with action, method, fields
        """
        forms = []

        for form_tag in soup.find_all('form'):
            action = form_tag.get('action', '')
            method = form_tag.get('method', 'GET').upper()

            # Resolve action URL
            if action and base_url:
                action = urljoin(base_url, action)

            # Extract fields
            fields = []
            for input_tag in form_tag.find_all('input'):
                field_info = {
                    'name': input_tag.get('name', ''),
                    'type': input_tag.get('type', 'text'),
                    'value': input_tag.get('value', ''),
                }

                if field_info['name']:  # Only include named fields
                    fields.append(field_info)

            # Extract select fields
            for select_tag in form_tag.find_all('select'):
                field_info = {
                    'name': select_tag.get('name', ''),
                    'type': 'select',
                    'options': [],
                }

                for option in select_tag.find_all('option'):
                    field_info['options'].append({
                        'value': option.get('value', ''),
                        'text': option.get_text(strip=True),
                    })

                if field_info['name']:
                    fields.append(field_info)

            # Extract textarea fields
            for textarea_tag in form_tag.find_all('textarea'):
                field_info = {
                    'name': textarea_tag.get('name', ''),
                    'type': 'textarea',
                    'value': textarea_tag.get_text(strip=True),
                }

                if field_info['name']:
                    fields.append(field_info)

            forms.append({
                'action': action,
                'method': method,
                'fields': fields,
            })

        return forms

    # ========== Element Finding ==========

    def find_element(
        self,
        soup: BeautifulSoup,
        selector: str,
        selector_type: str = "css"
    ) -> Optional[Tag]:
        """
        Find a single element by selector

        Args:
            soup: BeautifulSoup object
            selector: CSS selector or XPath expression
            selector_type: 'css' or 'xpath'

        Returns:
            Matched element or None
        """
        if selector_type == "css":
            return soup.select_one(selector)
        elif selector_type == "xpath":
            return self._find_by_xpath(soup, selector)
        else:
            raise ValueError(f"Unsupported selector_type: {selector_type}")

    def find_all(
        self,
        soup: BeautifulSoup,
        selector: str,
        selector_type: str = "css"
    ) -> List[Tag]:
        """
        Find all elements by selector

        Args:
            soup: BeautifulSoup object
            selector: CSS selector or XPath expression
            selector_type: 'css' or 'xpath'

        Returns:
            List of matched elements
        """
        if selector_type == "css":
            return soup.select(selector)
        elif selector_type == "xpath":
            return self._find_all_by_xpath(soup, selector)
        else:
            raise ValueError(f"Unsupported selector_type: {selector_type}")

    # ========== XPath Support ==========

    def _find_by_xpath(
        self,
        soup: BeautifulSoup,
        xpath: str
    ) -> Optional[Tag]:
        """
        Find single element using XPath

        Args:
            soup: BeautifulSoup object
            xpath: XPath expression

        Returns:
            Matched element or None
        """
        elements = self._find_all_by_xpath(soup, xpath)
        return elements[0] if elements else None

    def _find_all_by_xpath(
        self,
        soup: BeautifulSoup,
        xpath: str
    ) -> List[Tag]:
        """
        Find all elements using XPath

        Args:
            soup: BeautifulSoup object
            xpath: XPath expression

        Returns:
            List of matched elements
        """
        try:
            # Convert BeautifulSoup to lxml
            lxml_doc = lxml_html.fromstring(str(soup))

            # Apply XPath
            result = lxml_doc.xpath(xpath)

            # Convert lxml elements back to BeautifulSoup Tags
            elements = []
            for elem in result:
                if isinstance(elem, lxml_html.HtmlElement):
                    # Create new BeautifulSoup from the element
                    elem_html = etree.tostring(elem, encoding='unicode')
                    elem_soup = BeautifulSoup(elem_html, self.parser)
                    if elem_soup.contents:
                        elements.append(elem_soup.contents[0])

            return elements
        except Exception as e:
            # If XPath fails, return empty list
            return []

    # ========== Attribute Extraction ==========

    def get_attributes(
        self,
        element: Tag
    ) -> Dict[str, str]:
        """
        Get all attributes of an element

        Args:
            element: BeautifulSoup Tag element

        Returns:
            Dictionary of attributes
        """
        if not isinstance(element, Tag):
            return {}

        return {k: v for k, v in element.attrs.items()}

    # ========== XPath Helper ==========

    def get_xpath(
        self,
        element: Tag
    ) -> str:
        """
        Get XPath expression for an element

        Args:
            element: BeautifulSoup Tag element

        Returns:
            XPath string
        """
        parts = []

        while element and element.parent:
            # Get element tag
            if isinstance(element, Tag):
                tag = element.name

                # Count siblings with same tag
                siblings = [s for s in element.parent.children if isinstance(s, Tag) and s.name == tag]
                index = siblings.index(element) + 1

                # Add index if multiple siblings, or if it's a child tag (not root html)
                if len(siblings) > 1 or (tag != 'html' and tag != 'body'):
                    parts.append(f"{tag}[{index}]")
                else:
                    parts.append(tag)

            element = element.parent

        return '/' + '/'.join(reversed(parts))


# Convenience function for parsing multiple pages
def parse_html(
    html_content: str,
    extract_links: bool = True,
    extract_images: bool = True,
    extract_text: bool = True,
    base_url: Optional[str] = None
) -> Dict[str, Any]:
    """
    Parse HTML and extract common data in one call

    Args:
        html_content: HTML string
        extract_links: Extract links
        extract_images: Extract images
        extract_text: Extract text
        base_url: Base URL for resolving relative URLs

    Returns:
        Dictionary with extracted data
    """
    parser = HTMLParser()
    soup = parser.parse(html_content)

    result = {}

    if extract_text:
        result['title'] = parser.extract_title(soup)
        result['text'] = parser.extract_text(soup)
        result['meta'] = parser.extract_meta(soup)

    if extract_links:
        result['links'] = parser.extract_links(soup, base_url)

    if extract_images:
        result['images'] = parser.extract_images(soup, base_url)

    return result
