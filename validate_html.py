import sys

# A simple stack class using a list, just like we learned in class
class Stack:
    def __init__(self):
        self.items = []
        
    def push(self, item):
        self.items.append(item)
        
    def pop(self):
        if self.is_empty():
            return None
        return self.items.pop()
        
    def peek(self):
        if self.is_empty():
            return None
        return self.items[-1]
        
    def is_empty(self):
        return len(self.items) == 0

# This function reads the file content and breaks it down into tokens
def tokenize(content):
    tokens = []
    i = 0
    line = 1
    n = len(content)
    
    # loop through the content character by character
    while i < n:
        if content[i] == '\n':
            line += 1
            i += 1
            
        elif content[i] == '<':
            start_line = line
            
            # check if it's a comment
            if content.startswith('<!--', i):
                end = content.find('-->', i + 4)
                if end == -1:
                    return None, "Line " + str(start_line) + ": Unclosed comment"
                
                # count newlines inside the comment so line numbers stay correct
                for k in range(i, end + 3):
                    if content[k] == '\n':
                        line += 1
                tokens.append(('comment', start_line))
                i = end + 3
                
            # check if it's the doctype or another declaration
            elif content.startswith('<!', i):
                end = content.find('>', i + 2)
                if end == -1:
                    return None, "Line " + str(start_line) + ": Unclosed declaration"
                decl = content[i:end+1]
                for k in range(i, end + 1):
                    if content[k] == '\n':
                        line += 1
                tokens.append(('doctype', start_line, decl))
                i = end + 1
                
            # check if it's a closing tag
            elif content.startswith('</', i):
                end = content.find('>', i + 2)
                if end == -1:
                    return None, "Line " + str(start_line) + ": Unclosed closing tag"
                tag_content = content[i+2:end].strip()
                for k in range(i, end + 1):
                    if content[k] == '\n':
                        line += 1
                tokens.append(('close', start_line, tag_content))
                i = end + 1
                
            # otherwise it's an opening tag
            else:
                j = i + 1
                in_quote = False
                quote_char = ''
                
                # need to make sure we don't stop at a > inside quotes like <p title="3 > 2">
                while j < n:
                    if in_quote:
                        if content[j] == quote_char:
                            in_quote = False
                    else:
                        if content[j] == '"' or content[j] == "'":
                            in_quote = True
                            quote_char = content[j]
                        elif content[j] == '>':
                            break
                    j += 1
                    
                if j == n:
                    return None, "Line " + str(start_line) + ": Unclosed opening tag"
                
                tag_content = content[i+1:j]
                for k in range(i, j + 1):
                    if content[k] == '\n':
                        line += 1
                
                # get the tag name, it's the first word before any spaces
                parts = tag_content.split()
                if len(parts) == 0:
                    return None, "Line " + str(start_line) + ": Empty tag"
                tag_name = parts[0]
                
                tokens.append(('open', start_line, tag_name))
                i = j + 1
                
        else:
            # it's just regular text
            start_line = line
            j = i
            while j < n and content[j] != '<':
                if content[j] == '\n':
                    line += 1
                j += 1
                
            text = content[i:j]
            # only save the text token if it's not just empty spaces
            if text.strip() != "":
                tokens.append(('text', start_line, text))
            i = j
            
    return tokens, None

# This function checks if the tokens follow all the HTML rules
def validate_html(tokens):
    if tokens is None:
        return False
        
    stack = Stack()
    html_child_count = 0
    in_html = False
    in_head = False
    in_body = False
    doctype_seen = False
    html_seen = False
    
    # the void elements that don't need closing tags
    void_elements = ['br', 'hr', 'img', 'meta', 'link', 'input']
    
    for token in tokens:
        t_type = token[0]
        t_line = token[1]
        
        if t_type == 'doctype':
            if doctype_seen:
                print("Line " + str(t_line) + ": Multiple doctypes")
                return False
            
            # check doctype without caring about case or extra spaces
            decl = token[2].lower().replace(' ', '')
            if decl != '<!doctypehtml>':
                print("Line " + str(t_line) + ": Invalid doctype")
                return False
            doctype_seen = True
            
        elif t_type == 'open':
            tag_name = token[2].lower()
            
            # remove trailing slash if it's written like <br/>
            if tag_name.endswith('/'):
                tag_name = tag_name[:-1]
                
            if tag_name == 'html':
                if not doctype_seen:
                    print("Line " + str(t_line) + ": Missing doctype before html")
                    return False
                if html_seen:
                    print("Line " + str(t_line) + ": Multiple html tags")
                    return False
                if not stack.is_empty():
                    print("Line " + str(t_line) + ": html must be root")
                    return False
                html_seen = True
                in_html = True
                stack.push(('html', t_line))
                
            elif tag_name == 'head':
                if not in_html or html_child_count != 0:
                    print("Line " + str(t_line) + ": head must be first child of html")
                    return False
                in_head = True
                html_child_count = 1
                stack.push(('head', t_line))
                
            elif tag_name == 'body':
                if not in_html or html_child_count != 1:
                    print("Line " + str(t_line) + ": body must be second child of html")
                    return False
                in_head = False
                in_body = True
                html_child_count = 2
                stack.push(('body', t_line))
                
            else:
                # ordinary tags can only go inside head or body
                if not in_head and not in_body:
                    print("Line " + str(t_line) + ": Tag " + tag_name + " outside head or body")
                    return False
                    
                # don't push void elements to the stack
                if tag_name not in void_elements:
                    stack.push((tag_name, t_line))
                    
        elif t_type == 'close':
            tag_name = token[2].lower()
            
            # void elements shouldn't have closing tags
            if tag_name in void_elements:
                print("Line " + str(t_line) + ": Void element " + tag_name + " should not have a closing tag")
                return False
                
            if stack.is_empty():
                print("Line " + str(t_line) + ": Unexpected closing tag </" + tag_name + ">")
                return False
                
            top_tag, top_line = stack.pop()
            
            # check if the closing tag matches the most recent opening tag
            if top_tag != tag_name:
                print("Line " + str(t_line) + ": Expected </" + top_tag + ">, found </" + tag_name + ">")
                return False
                
            if tag_name == 'html':
                in_html = False
            elif tag_name == 'head':
                in_head = False
            elif tag_name == 'body':
                in_body = False
                
        elif t_type == 'text':
            # text is allowed in body, or inside elements within head/body
            # but NOT directly inside html or head
            if stack.is_empty():
                print("Line " + str(t_line) + ": Text not allowed outside html")
                return False
            top_tag = stack.peek()[0]
            if top_tag == 'html' or top_tag == 'head':
                print("Line " + str(t_line) + ": Text not allowed directly inside " + top_tag)
                return False
                
    # final checks after reading the whole file
    if not doctype_seen:
        print("Missing doctype")
        return False
    if not html_seen:
        print("Missing html tag")
        return False
    if html_child_count < 2:
        print("html must have head and body children")
        return False
        
    # if the stack isn't empty, some tags were left open
    if not stack.is_empty():
        top_tag, top_line = stack.pop()
        print("Line " + str(top_line) + ": Unclosed tag <" + top_tag + ">")
        return False
        
    return True

def main():
    if len(sys.argv) < 2:
        print("Usage: python html_validator.py <filename.html>")
        return
        
    filename = sys.argv[1]
    
    try:
        f = open(filename, 'r', encoding='utf-8')
        content = f.read()
        f.close()
    except Exception as e:
        print("Error reading file: " + str(e))
        return
        
    tokens, error = tokenize(content)
    if error is not None:
        print(error)
        return
        
    if validate_html(tokens):
        print("Valid HTML")

if __name__ == '__main__':
    main()