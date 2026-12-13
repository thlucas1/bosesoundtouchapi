# external package imports.
import sys
from datetime import datetime, timedelta, timezone
from xml.etree.ElementTree import Element, ParseError, fromstring

"""
Utility module of helper functions.
"""

def static_init(cls):
    """
    Define the decorator used to call an initializer for a class with all static methods.
    This allows static variables to be initialized one time for the class.
    """
    if getattr(cls, "static_init", None):
        cls.static_init()
    return cls


def export(fn):
    """
    Define the decorator used to modify a module's "__all__" variable.
    This avoids us having to manually modify a module's "__all__" variable when adding new classes.
    """
    mod = sys.modules[fn.__module__]
    if hasattr(mod, '__all__'):
        mod.__all__.append(fn.__name__)
    else:
        mod.__all__ = [fn.__name__]

    return fn
    

class Event:
    """
    C# like event processing in Python3.

    <details>
        <summary>View Sample Code</summary>
    ```python
    # Define the class that will be raising events:
    class MyFileWatcher:
        def __init__(self):
            self.fileChanged = Event()      # define event

        def watchFiles(self):
            source_path = "foo"
            self.fileChanged(source_path)   # fire event

    def log_file_change(source_path):       # event handler 1
        print "%r changed." % (source_path,)

    def log_file_change2(source_path):      # event handler 2
        print "%r changed!" % (source_path,)

    # Define the code that will be handling raised events.
    watcher              = MyFileWatcher()
    watcher.fileChanged += log_file_change2
    watcher.fileChanged += log_file_change
    watcher.fileChanged -= log_file_change2
    watcher.watchFiles()
    ```
    </details>
    """

    def __init__(self, *args) -> None:
        """
        Initializes a new instance of the class.
        """
        self.handlers = set()

    def fire(self, *args, **kargs):
        """
        Calls (i.e. "fires") all method handlers defined for this event.
        """
        for handler in self.handlers:
            handler(*args, **kargs)

    def getHandlerCount(self):
        """
        Returns the number of method handlers defined for this event.
        """
        return len(self.handlers)

    def handle(self, handler):
        """
        Adds a method handler for this event.
        """
        self.handlers.add(handler)
        return self

    def unhandle(self, handler):
        """
        Removes the specified method handler for this event.

        Args:
            handler (object):
                The method handler to remove.

        This method will not throw an exception.
        """
        try:
            self.handlers.remove(handler)
        except:
            pass   # ignore exceptions.
        return self

    def unhandle_all(self):
        """
        Removes all method handlers (if any) for this event.

        This method will not throw an exception.
        """
        try:
            self.handlers.clear()
        except:
            pass   # ignore exceptions.
        return self

    # alias method definitions.
    __iadd__ = handle
    __isub__ = unhandle
    __call__ = fire
    __len__  = getHandlerCount


def _xmlFind(root:Element, tag:str, default=None, defaultNoText=None) -> str:
    """
    Finds the specified xml node tag in the Element object, and returns it's inner text value.
    
    Args:
        root (xml.etree.ElementTree.Element)
            The Element object to search.
        tag (str):
            The xml node tag to search for.
        default:
            A default value to assign if the xml node tag was not found.
        defaultNoText:
            A default value to assign if the xml node tag WAS found, but had no text.
            For example: "<skipEnabled />"
            
    Returns:
        The text value of the specified xml node tag if found; otherwise, the default value.
    """
    if root is None:
        return default

    # if root IS the tag, then process the root.
    if root.tag == tag:
        if root.text is None:
            return defaultNoText
        else:
            return root.text

    # try to find the tag - if not found then return default value.
    result = root.find(tag)
    if result is None:
        return default
    
    # if the tag exists, but no inner value, then return defaultNoText value.
    if result.text is None:
        return defaultNoText
    
    # otherwise return the text.
    return result.text


def _xmlFindBool(root:Element, name:str, default:bool=None) -> bool:
    """
    Finds the specified xml node name in the root Element object and returns its value
    as a boolean.  The default argument is returned if the xml node name is not found.
    
    Args:
        root (xml.etree.ElementTree.Element)
            The Element object to search.
        name (str):
            The xml node name to search for.
        default (bool):
            A default value to assign if the xml node name was not found.
            
    Returns:
        The boolean value assigned to the specified xml node name if found; 
        otherwise, the default value.
    """
    elmNode = root.find(name)
    if elmNode is None:
        return default
    if elmNode.text is None:  # the node is there, but the text is not set (e.g. <isFavorite />)
        return True
    return elmNode.text.lower() in ('true', '1', 'yes', 'on')


def _xmlFindInt(root:Element, name:str, default:int=None) -> int:
    """
    Finds the specified xml node name in the root Element object and returns its value
    as a integer.  The default argument is returned if the xml node name is not found.
    
    Args:
        root (xml.etree.ElementTree.Element)
            The Element object to search.
        name (str):
            The xml node name to search for.
        default (int):
            A default value to assign if the xml node name was not found.
            
    Returns:
        The integer value assigned to the specified xml node name if found; 
        otherwise, the default value.
    """
    elmNode = root.find(name)
    if elmNode is None or elmNode.text is None:
        return default
    return int(elmNode.text)


def _xmlGetAttrBool(root:Element, name:str, default:bool=None) -> bool:
    """
    Finds the specified xml attribute name in the root Element object and returns its value
    as a boolean.  The default argument is returned if the xml attribute name is not found.

    Args:
        root (xml.etree.ElementTree.Element)
            The Element object to search.
        name (str):
            The xml attribute name to search for.
        default (bool):
            A default value to assign if the xml attribute name was not found.
            
    Returns:
        The boolean value assigned to the specified xml attribute name if found; 
        otherwise, the default value.
    """
    elmAttr = root.get(name)
    if elmAttr is None:
        return default
    return elmAttr.lower() in ('true', '1', 'yes', 'on')


def _xmlGetAttrInt(root:Element, name:str, default:int=None) -> int:
    """
    Finds the specified xml attribute name in the root Element object and returns its value
    as a integer.  The default argument is returned if the xml attribute name is not found.

    Args:
        root (xml.etree.ElementTree.Element)
            The Element object to search.
        name (str):
            The xml attribute name to search for.
        default (int):
            A default value to assign if the xml attribute name was not found.
            
    Returns:
        The integer value assigned to the specified xml attribute name if found; 
        otherwise, the default value.
    """
    elmAttr = root.get(name)
    if elmAttr is None:
        return default
    return int(elmAttr)


def GetUtcNowOffset(
    days:int=0,
    hours:int=0,
    minutes:int=0,
    seconds:int=0,
    ) -> float:
    """
    Returns a Unix millisecond timestamp value from the current utc datetime for the
    difference specified by input arguments.
    
    """
    # get current utc datetime (in a timezone aware datetime instance).
    dtUtc:datetime = datetime.now(timezone.utc)
    
    # get offset timedelta.
    dtUtcOffset = (dtUtc + timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds))
    
    # convert to unix timestamp (# of seconds since epoch date of 1970/01/01).
    dtUtcUnixTS:float = dtUtcOffset.timestamp()
   
    # return unix milliseconds timestamp value.
    return dtUtcUnixTS


def DecodeDeviceText(data) -> str:
    """
    Decodes text (bytes) received from a SoundTouch device into a string.

    Args:
        data (bytes | bytearray | str):
            Data received from the device (http response body or websocket message).

    Returns:
        The decoded string, or None if data is None.

    SoundTouch devices normally send UTF-8 encoded text.  Some firmware versions however
    send metadata that was supplied by a UPnP / DLNA media server (e.g. a track title or
    artist name that contains umlauts such as "ü") encoded as ISO-8859-1 (Latin-1), even
    though the xml declares (or implies) UTF-8.  Strict UTF-8 decoding of such data fails with
    "'utf-8' codec can't decode byte 0xfc ...".  This method falls back to ISO-8859-1 in that
    case, so the text is still decoded correctly.
    """
    if data is None:
        return None
    if isinstance(data, str):
        return data
    data = bytes(data)
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        return data.decode('iso-8859-1')


def ParseDeviceXml(data) -> Element:
    """
    Parses xml (bytes or string) received from a SoundTouch device into an Element.

    Args:
        data (bytes | bytearray | str):
            Xml data received from the device (http response body or websocket message).

    Returns:
        The root Element of the parsed xml.

    Raises:
        xml.etree.ElementTree.ParseError:
            If the data is not well-formed xml.

    Valid UTF-8 data is parsed exactly as before.  If the data is not valid UTF-8 (see
    `DecodeDeviceText` for when SoundTouch devices send ISO-8859-1 encoded text), it is
    decoded as ISO-8859-1 and parsed again instead of failing.
    """
    if isinstance(data, (bytes, bytearray)):
        try:
            return fromstring(data)
        except ParseError:
            try:
                bytes(data).decode('utf-8')
            except UnicodeDecodeError:
                # not an xml problem, but an encoding problem - parse the decoded text instead.
                return fromstring(DecodeDeviceText(data))
            raise
    return fromstring(data)
