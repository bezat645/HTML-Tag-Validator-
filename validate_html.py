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

                        
        
           