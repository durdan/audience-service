from typing import Dict, Any
import json
import xml.etree.ElementTree as ET
from ..models.data_models import TranslationResult

class TranslationError(Exception):
    pass

class TranslationService:
    
    def translate(self, data: Dict[str, Any], source_format: str, target_format: str) -> TranslationResult:
        if not data:
            return TranslationResult(
                original_format=source_format,
                target_format=target_format,
                data={},
                success=False,
                error_message="No data provided"
            )
        
        try:
            if source_format == "json" and target_format == "xml":
                return self._json_to_xml(data, source_format, target_format)
            elif source_format == "xml" and target_format == "json":
                return self._xml_to_json(data, source_format, target_format)
            elif source_format == target_format:
                return TranslationResult(
                    original_format=source_format,
                    target_format=target_format,
                    data=data,
                    success=True
                )
            else:
                return TranslationResult(
                    original_format=source_format,
                    target_format=target_format,
                    data={},
                    success=False,
                    error_message=f"Unsupported translation: {source_format} to {target_format}"
                )
        except Exception as e:
            return TranslationResult(
                original_format=source_format,
                target_format=target_format,
                data={},
                success=False,
                error_message=str(e)
            )
    
    def _json_to_xml(self, data: Dict[str, Any], source_format: str, target_format: str) -> TranslationResult:
        root = ET.Element("root")
        self._dict_to_xml(data, root)
        xml_str = ET.tostring(root, encoding='unicode')
        
        return TranslationResult(
            original_format=source_format,
            target_format=target_format,
            data={"xml": xml_str},
            success=True
        )
    
    def _dict_to_xml(self, data: Dict[str, Any], parent: ET.Element):
        for key, value in data.items():
            element = ET.SubElement(parent, str(key))
            if isinstance(value, dict):
                self._dict_to_xml(value, element)
            else:
                element.text = str(value)
    
    def _xml_to_json(self, data: Dict[str, Any], source_format: str, target_format: str) -> TranslationResult:
        if "xml" not in data:
            raise TranslationError("XML data not found in input")
        
        root = ET.fromstring(data["xml"])
        json_data = self._xml_to_dict(root)
        
        return TranslationResult(
            original_format=source_format,
            target_format=target_format,
            data=json_data,
            success=True
        )
    
    def _xml_to_dict(self, element: ET.Element) -> Dict[str, Any]:
        result = {}
        for child in element:
            if len(child) == 0:
                result[child.tag] = child.text
            else:
                result[child.tag] = self._xml_to_dict(child)
        return result