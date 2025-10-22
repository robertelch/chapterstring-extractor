from dataclasses import dataclass

@dataclass(frozen=True)
class ConversionConfig:
    use_series_titles: bool = True
    extract_titles: bool = True
    extract_serials: bool = True
    extract_volumes: bool = True