"""Factory for creating appropriate video extractors."""

from typing import List, Optional

from .base import BaseExtractor
from .generic import GenericExtractor
from .youtube import YouTubeExtractor
from ..utils.exceptions import UnsupportedURLError
from ..utils import logger
from ..utils.constants import DEFAULT_LANGUAGES


class ExtractorFactory:
    """Factory for creating video extractors based on URL."""

    def __init__(self, languages: Optional[List[str]] = None) -> None:
        """Initialize factory.

        Args:
            languages: List of language codes to prefer for subtitles
        """
        self.languages = languages or DEFAULT_LANGUAGES
        self._extractors: List[BaseExtractor] = [
            YouTubeExtractor(languages=self.languages),
            GenericExtractor(languages=self.languages),
        ]
        self.logger = logger

    def get_extractor(self, url: str) -> BaseExtractor:
        """Get appropriate extractor for the given URL.

        Args:
            url: Video URL

        Returns:
            BaseExtractor instance that can handle the URL

        Raises:
            UnsupportedURLError: If no extractor can handle the URL
        """
        if not url or not isinstance(url, str):
            self.logger.error(f"Invalid URL provided: {url}")
            raise UnsupportedURLError("invalid_url")

        url = url.strip()

        for extractor in self._extractors:
            if extractor.can_handle(url):
                self.logger.debug(f"Using {extractor.__class__.__name__} for URL: {url}")
                return extractor

        self.logger.warning(f"No extractor found for URL: {url}")
        raise UnsupportedURLError("unsupported_url")

    def register_extractor(self, extractor: BaseExtractor) -> None:
        """Register a custom extractor.

        Args:
            extractor: A BaseExtractor instance to register
        """
        self._extractors.append(extractor)
        self.logger.info(f"Registered custom extractor: {extractor.__class__.__name__}")
