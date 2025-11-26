# Implementation Plan

- [x] 1. Update toxicity keyword detection


  - Add "shit" and "worse" to low-level toxicity keywords in the fallback_sentiment_analysis function
  - Verify keywords are detected with word boundary matching
  - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_




- [x] 2. Enhance reply UI in post detail template

  - [x] 2.1 Add reply buttons to nested reply comments

    - Add reply button to each reply comment (not just parent comments)
    - Include data attributes for comment-id and author username


    - Style consistently with existing reply buttons
    - _Requirements: 1.1, 1.2, 1.3_
  
  - [x] 2.2 Implement reply count display

    - Add reply count element next to each comment that has replies


    - Format as "X replies" (plural) or "1 reply" (singular)
    - Only display when reply count > 0
    - Style with subtle color (#8e8e8e) and small font
    - _Requirements: 4.1, 4.2, 4.3_
  

  - [x] 2.3 Add collapse/expand toggle functionality

    - Add collapse/expand button for comments with replies
    - Use "▼" icon for expanded, "▶" for collapsed
    - Position button near reply count
    - Add data attribute for comment-id
    - _Requirements: 5.1, 5.2, 5.3, 5.5_


  
  - [x] 2.4 Enhance reply display with toxicity badges

    - Add toxicity badge display to reply comments (intense, medium, low)
    - Include author reputation score in replies
    - Add delete button for user's own replies
    - Style replies with proper indentation and visual hierarchy
    - _Requirements: 7.4, 6.1, 6.2_

- [x] 3. Implement JavaScript functionality for reply interactions

  - [x] 3.1 Create toggleReplies function

    - Implement collapse/expand functionality for reply threads
    - Toggle visibility of replies-container element
    - Update toggle button icon (▼ ↔ ▶)
    - Store collapsed state in session memory
    - _Requirements: 5.1, 5.2, 5.3, 5.4_
  
  - [x] 3.2 Enhance handleReplySubmit function


    - Update to add replies dynamically without page reload
    - Create and insert reply DOM element with proper styling
    - Update reply count after successful submission
    - Show success notification
    - Handle blocked/error responses
    - _Requirements: 1.3, 1.4, 1.5, 7.1, 7.2, 7.3_
  
  - [x] 3.3 Create addReplyToDOM function

    - Build reply comment HTML structure dynamically
    - Include author info, reputation, toxicity badges
    - Apply proper nesting and indentation
    - Attach event listeners to new reply elements
    - Animate reply appearance
    - _Requirements: 1.4, 1.5, 2.1, 2.2, 2.3_
  
  - [x] 3.4 Implement updateReplyCount function

    - Update reply count display when new reply added
    - Handle singular/plural text formatting
    - Show/hide reply count element based on count
    - Update collapse/expand button visibility
    - _Requirements: 4.1, 4.2, 4.3, 4.4_
  
  - [x] 3.5 Add event listeners for nested reply buttons

    - Attach click handlers to reply buttons on nested comments
    - Ensure only one reply form is open at a time
    - Handle cancel button clicks
    - Focus input field when reply form opens
    - _Requirements: 1.1, 1.2, 3.1, 3.2, 3.3_

- [x] 4. Update feed template with reply indicators


  - Add reply count display in feed comment previews
  - Show "View conversation" link for comments with replies
  - Update comment count to include all nested replies
  - Style reply indicators consistently with post detail page
  - _Requirements: 4.1, 4.2, 4.3_

- [x] 5. Verify moderation rules apply to replies

  - Confirm toxicity analysis runs on reply submission
  - Verify reputation penalties apply to toxic replies
  - Test blocking of intensive toxic replies (reputation < 5.0)
  - Ensure reputation < 5.0 blocks all reply submissions
  - Verify delete functionality works for replies
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 6. Add CSS styling for enhanced reply UI



  - Style collapse/expand toggle buttons
  - Add reply count styling
  - Enhance visual hierarchy with indentation
  - Style nested reply forms
  - Add hover effects and transitions
  - Ensure responsive design for mobile
  - _Requirements: 2.1, 2.2, 2.3, 2.4_
