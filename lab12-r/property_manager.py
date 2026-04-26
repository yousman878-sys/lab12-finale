import os
import uuid
from datetime import date
from lxml import etree
from decimal import Decimal


XML_PARSER = etree.XMLParser(remove_blank_text=True)

class PropertyManager:
    """Manages real estate property data with XML storage and XSD validation"""
    
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.xml_file = os.path.join(data_dir, 'properties.xml')
        self.xsd_file = 'schema.xsd'
        self.namespace = 'http://realestate.lab12.edu/2026'
        
        os.makedirs(data_dir, exist_ok=True)
        
        # Load XSD schema
        try:
            with open(self.xsd_file, 'rb') as f:
                self.xsd_doc = etree.parse(f)
                self.xsd_schema = etree.XMLSchema(self.xsd_doc)
        except Exception as e:
            raise Exception(f"Error loading schema: {str(e)}")
        
        # Initialize XML file if it doesn't exist
        if not os.path.exists(self.xml_file):
            self._create_empty_xml()
    
    def _create_empty_xml(self):
        """Create an empty XML file with root element"""
        ns = '{' + self.namespace + '}'
        root = etree.Element(f'{ns}properties', nsmap={None: self.namespace})
        tree = etree.ElementTree(root)
        etree.indent(tree, space='    ')
        tree.write(self.xml_file, xml_declaration=True, encoding='UTF-8', pretty_print=True)
    
    def _load_xml(self):
        """Load XML tree from file"""
        try:
            tree = etree.parse(self.xml_file, XML_PARSER)
            return tree
        except Exception as e:
            raise Exception(f"Error loading XML file: {str(e)}")
    
    def _save_xml(self, tree):
        """Save XML tree to file with validation and proper formatting.
        
        This method validates the XML against the XSD schema before saving,
        ensuring data integrity and structure compliance. It then saves the
        XML with pretty printing to maintain readable, structured formatting.
        
        Args:
            tree (etree.ElementTree): The XML tree to save
            
        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            # Validate against XSD schema to ensure structural integrity
            if not self.xsd_schema.validate(tree):
                error_log = self.xsd_schema.error_log
                errors = [f"Line {err.line}: {err.message}" for err in error_log]
                return False, f"Validation errors: {', '.join(errors[:3])}"
            
            # Save with pretty printing to ensure structured, readable XML
            etree.indent(tree, space='    ')
            tree.write(self.xml_file, xml_declaration=True, encoding='UTF-8', pretty_print=True)
            return True, "Data saved successfully"
        except Exception as e:
            return False, f"Error saving XML: {str(e)}"
    
    def add_property(self, property_data):
        """Add a new property to the XML database.
        
        This method takes property data as a dictionary, converts it to a properly
        structured XML element, appends it to the root element, and saves the
        updated XML file with validation against the XSD schema.
        
        Args:
            property_data (dict): Dictionary containing all property information
            
        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            tree = self._load_xml()
            root = tree.getroot()
            
            # Generate unique ID if not provided
            if 'id' not in property_data or not property_data['id']:
                property_data['id'] = str(uuid.uuid4())[:8]
            
            # Create property element with proper XML structure
            prop_elem = self._dict_to_xml_element(property_data)
            root.append(prop_elem)
            
            # Save with validation and pretty printing for structured output
            return self._save_xml(tree)
        except Exception as e:
            return False, f"Error adding property: {str(e)}"
    
    def _dict_to_xml_element(self, data):
        """Convert dictionary to XML element with proper nesting and structure.
        
        This method creates a well-formed XML element from a Python dictionary,
        handling nested dictionaries, lists, and simple values. It ensures that
        the XML structure matches the XSD schema requirements, including required
        elements that must be present even if empty.
        
        Args:
            data (dict): The property data as a dictionary
            
        Returns:
            etree.Element: The XML element representing the property
        """
        ns = '{' + self.namespace + '}'
        prop = etree.Element(f'{ns}property')
        
        # Define required and optional elements for proper structure
        required_simple = ['id', 'title']
        optional_simple = ['description']
        required_simple_after_desc = ['type', 'status']
        required_nested = ['price', 'location', 'details']
        optional_nested_after_details = ['features']
        required_nested_after_features = ['contact']
        required_simple_after_nested = ['dateAdded']
        optional_nested_after = ['images']
        
        # Process simple elements first
        for key in required_simple:
            if key in data:
                value = data.get(key)
                elem = etree.SubElement(prop, f'{ns}{key}')
                elem.text = str(value) if value is not None else ''
        
        # Process optional description
        for key in optional_simple:
            if key in data:
                value = data.get(key)
                elem = etree.SubElement(prop, f'{ns}{key}')
                elem.text = str(value) if value is not None else ''
        
        # Process remaining simple elements
        for key in required_simple_after_desc:
            if key in data:
                value = data.get(key)
                elem = etree.SubElement(prop, f'{ns}{key}')
                elem.text = str(value) if value is not None else ''
        
        # Process nested elements
        for key in required_nested:
            if key in data:
                value = data.get(key)
                if isinstance(value, dict):
                    elem = etree.SubElement(prop, f'{ns}{key}')
                    self._add_nested_elements(elem, value, key)
        
        # Process optional features after details
        for key in optional_nested_after_details:
            if key in data:
                value = data.get(key)
                if isinstance(value, list):
                    elem = etree.SubElement(prop, f'{ns}{key}')
                    list_tag = 'feature'
                    for item in value:
                        item_elem = etree.SubElement(elem, f'{ns}{list_tag}')
                        item_elem.text = str(item)
        
        # Process contact after features
        for key in required_nested_after_features:
            if key in data:
                value = data.get(key)
                if isinstance(value, dict):
                    elem = etree.SubElement(prop, f'{ns}{key}')
                    self._add_nested_elements(elem, value, key)
        
        # Process simple elements after nested
        for key in required_simple_after_nested:
            if key in data:
                value = data.get(key)
                elem = etree.SubElement(prop, f'{ns}{key}')
                elem.text = str(value) if value is not None else ''
        
        # Process nested elements after simple
        for key in optional_nested_after:
            if key in data:
                value = data.get(key)
                if isinstance(value, list):
                    elem = etree.SubElement(prop, f'{ns}{key}')
                    list_tag = 'image'
                    import json
                    for item in value:
                        item_elem = etree.SubElement(elem, f'{ns}{list_tag}')
                        item_elem.text = json.dumps(item) if isinstance(item, dict) else str(item)
        
        return prop
    
    def _add_nested_elements(self, parent_elem, data, parent_key):
        """Add nested elements for complex types with proper required/optional handling.
        
        Args:
            parent_elem: The parent XML element
            data: The nested dictionary data
            parent_key: The key of the parent element
        """
        ns = '{' + self.namespace + '}'
        
        if parent_key == 'price':
            # Price: amount required, currency required (with default)
            amount = data.get('amount', '')
            currency = data.get('currency', 'DZD')
            amount_elem = etree.SubElement(parent_elem, f'{ns}amount')
            amount_elem.text = str(amount)
            currency_elem = etree.SubElement(parent_elem, f'{ns}currency')
            currency_elem.text = str(currency)
            
        elif parent_key == 'location':
            # Location: street, city, zipCode, province, country required; lat/lng optional
            required_loc = ['street', 'city', 'zipCode', 'province', 'country']
            optional_loc = ['latitude', 'longitude']
            for key in required_loc + optional_loc:
                if key in data or key in required_loc:
                    value = data.get(key, 'Algérie' if key == 'country' else '')
                    elem = etree.SubElement(parent_elem, f'{ns}{key}')
                    elem.text = str(value) if value is not None else ''
                    
        elif parent_key == 'details':
            # Details: follow exact schema order
            # surface (required), landArea (optional), rooms (required), bathrooms (required), kitchens (required), floors (optional), yearBuilt (optional), condition (required)
            elements_order = ['surface', 'landArea', 'rooms', 'bathrooms', 'kitchens', 'floors', 'yearBuilt', 'condition']
            for key in elements_order:
                if key in ['surface', 'rooms', 'bathrooms', 'kitchens', 'condition']:
                    value = data.get(key, '')
                    elem = etree.SubElement(parent_elem, f'{ns}{key}')
                    elem.text = str(value) if value is not None else ''
                elif key in ['landArea', 'floors', 'yearBuilt'] and key in data and data.get(key):
                    value = data.get(key)
                    elem = etree.SubElement(parent_elem, f'{ns}{key}')
                    elem.text = str(value) if value is not None else ''
                    
        elif parent_key == 'contact':
            # Contact: all elements required
            required_cont = ['name', 'email', 'phone', 'agentType']
            for key in required_cont:
                value = data.get(key, '')
                elem = etree.SubElement(parent_elem, f'{ns}{key}')
                elem.text = str(value) if value is not None else ''
    
    def _xml_element_to_dict(self, elem):
        """Convert XML element back to dictionary with proper structure.
        
        This method parses an XML element and reconstructs the nested dictionary
        structure that matches the original property data format. It handles
        nested elements, lists, and simple values correctly.
        
        Args:
            elem (etree.Element): The XML element to convert
            
        Returns:
            dict: The property data as a dictionary
        """
        result = {}
        ns = '{' + self.namespace + '}'
        
        for child in elem:
            tag = child.tag.replace(ns, '')
            
            # Check if child has children (nested structure)
            if len(child) > 0:
                if tag == 'features':
                    # Features are stored as a list of feature elements
                    result[tag] = [item.text for item in child if item.tag.endswith('feature')]
                elif tag == 'images':
                    # Images are stored as a list of image elements (JSON strings or dict repr)
                    import json
                    result[tag] = []
                    for item in child:
                        if item.tag.endswith('image'):
                            text = item.text
                            if text:
                                try:
                                    # Try to parse as JSON first
                                    result[tag].append(json.loads(text))
                                except json.JSONDecodeError:
                                    # Fall back to eval for old dict representations
                                    try:
                                        result[tag].append(eval(text))
                                    except:
                                        # If all else fails, store as string
                                        result[tag].append(text)
                else:
                    # Nested object like price, location, details, contact
                    nested = {}
                    for sub_child in child:
                        sub_tag = sub_child.tag.replace(ns, '')
                        nested[sub_tag] = sub_child.text
                    result[tag] = nested
            else:
                # Simple value element
                result[tag] = child.text
        
        return result
    
    def get_property(self, prop_id):
        """Get a property by ID"""
        try:
            tree = self._load_xml()
            root = tree.getroot()
            ns = '{' + self.namespace + '}'
            
            for prop in root.findall(f'{ns}property'):
                prop_dict = self._xml_element_to_dict(prop)
                if prop_dict.get('id') == prop_id:
                    return prop_dict
            
            return None
        except Exception as e:
            raise Exception(f"Error getting property: {str(e)}")
    
    def get_all_properties(self):
        """Get all properties"""
        try:
            tree = self._load_xml()
            root = tree.getroot()
            ns = '{' + self.namespace + '}'
            
            properties = []
            for prop in root.findall(f'{ns}property'):
                properties.append(self._xml_element_to_dict(prop))
            
            return properties
        except Exception as e:
            raise Exception(f"Error getting properties: {str(e)}")
    
    def update_property(self, prop_id, updated_data):
        """Update an existing property in the XML database.
        
        This method finds the property by ID, removes the old XML element,
        creates a new properly structured XML element from the updated data,
        and saves the changes with validation.
        
        Args:
            prop_id (str): The ID of the property to update
            updated_data (dict): Dictionary with updated property information
            
        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            tree = self._load_xml()
            root = tree.getroot()
            ns = '{' + self.namespace + '}'
            
            for prop in root.findall(f'{ns}property'):
                prop_dict = self._xml_element_to_dict(prop)
                if prop_dict.get('id') == prop_id:
                    # Remove old element
                    root.remove(prop)
                    
                    # Create updated element with proper structure
                    updated_data['id'] = prop_id
                    new_elem = self._dict_to_xml_element(updated_data)
                    root.append(new_elem)
                    
                    # Save with validation and pretty printing
                    return self._save_xml(tree)
            
            return False, f"Property with ID {prop_id} not found"
        except Exception as e:
            return False, f"Error updating property: {str(e)}"
    
    def delete_property(self, prop_id):
        """Delete a property"""
        try:
            tree = self._load_xml()
            root = tree.getroot()
            ns = '{' + self.namespace + '}'
            
            for prop in root.findall(f'{ns}property'):
                prop_dict = self._xml_element_to_dict(prop)
                if prop_dict.get('id') == prop_id:
                    root.remove(prop)
                    return self._save_xml(tree)
            
            return False, f"Property with ID {prop_id} not found"
        except Exception as e:
            return False, f"Error deleting property: {str(e)}"
    
    def search_properties(self, query):
        """Search properties by title or location"""
        properties = self.get_all_properties()
        query = query.lower()
        return [p for p in properties if 
                query in p.get('title', '').lower() or 
                query in p.get('location', {}).get('city', '').lower()]
    
    def filter_by_type(self, prop_type):
        """Filter properties by type"""
        properties = self.get_all_properties()
        return [p for p in properties if p.get('type') == prop_type]
    
    def filter_by_status(self, status):
        """Filter properties by status"""
        properties = self.get_all_properties()
        return [p for p in properties if p.get('status') == status]
    
    def filter_by_price_range(self, min_price, max_price):
        """Filter properties by price range"""
        properties = self.get_all_properties()
        result = []
        for p in properties:
            try:
                price = float(p.get('price', {}).get('amount', 0))
                if min_price <= price <= max_price:
                    result.append(p)
            except:
                pass
        return result
    
    def get_statistics(self):
        """Get statistics about properties"""
        properties = self.get_all_properties()
        
        stats = {
            'total': len(properties),
            'by_type': {},
            'by_status': {},
            'avg_price': 0,
            'avg_surface': 0
        }
        
        total_price = 0
        total_surface = 0
        count = 0
        
        for prop in properties:
            # Count by type
            prop_type = prop.get('type', 'Unknown')
            stats['by_type'][prop_type] = stats['by_type'].get(prop_type, 0) + 1
            
            # Count by status
            status = prop.get('status', 'Unknown')
            stats['by_status'][status] = stats['by_status'].get(status, 0) + 1
            
            # Calculate averages
            try:
                price = float(prop.get('price', {}).get('amount', 0))
                total_price += price
                count += 1
            except:
                pass
            
            try:
                surface = float(prop.get('details', {}).get('surface', 0))
                total_surface += surface
            except:
                pass
        
        stats['avg_price'] = round(total_price / count, 2) if count > 0 else 0
        stats['avg_surface'] = round(total_surface / len(properties), 2) if len(properties) > 0 else 0
        
        return stats
    
    def get_schema(self):
        """Get the XSD schema as string"""
        try:
            with open(self.xsd_file, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"Error loading schema: {str(e)}"
    
    def export_xml(self):
        """Export all properties as formatted XML"""
        try:
            with open(self.xml_file, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"Error exporting XML: {str(e)}"
