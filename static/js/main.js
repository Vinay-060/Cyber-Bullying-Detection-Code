// Enhanced JavaScript functionality for Instagram Clone with Animated Feedback

document.addEventListener('DOMContentLoaded', function() {
    // Handle comment submission
    const commentForms = document.querySelectorAll('.comment-form');
    commentForms.forEach(form => {
        form.addEventListener('submit', handleCommentSubmit);
    });

    // Handle post creation form
    const postForm = document.getElementById('post-form');
    if (postForm) {
        postForm.addEventListener('submit', handlePostSubmit);
    }
    
    // Add real-time sentiment preview
    const commentInputs = document.querySelectorAll('.comment-input');
    commentInputs.forEach(input => {
        input.addEventListener('input', showSentimentPreview);
    });
});

function showSentimentPreview(event) {
    const input = event.target;
    const text = input.value.trim().toLowerCase();
    
    // Cyberbullying detection with toxicity levels - including sexual harassment
    const intenseWords = ['kill yourself', 'kms', 'unalive', 'fuck you to the core', 'die', 'death', 'murder', 'violence', 'motherfucker', 'have sex with me', 'fuck you bitch', 'prostitute', 'nude', 'cum', 'blowjob', 'jucy pussy', 'bsdk', 'rndk'];
    const mediumWords = ['hate', 'stupid', 'idiot', 'worthless', 'garbage', 'disgusting', 'pathetic', 'loser', 'fuck', 'bitch', 'asshole', 'ugly af'];
    const lowWords = ['mid', 'flop', 'basic', 'crusty', 'zero riz', 'cringe', 'npc', 'cope harder', 'touch grass'];
    
    let preview = input.parentNode.querySelector('.sentiment-preview');
    if (!preview) {
        preview = document.createElement('div');
        preview.className = 'sentiment-preview';
        preview.style.cssText = `
            font-size: 13px; 
            margin-top: 8px; 
            padding: 8px 12px; 
            border-radius: 20px; 
            transition: all 0.4s ease;
            font-weight: 600;
            text-align: center;
            animation: pulseGlow 1.5s infinite;
        `;
        input.parentNode.appendChild(preview);
    }
    
    if (text.length < 3) {
        preview.style.display = 'none';
        return;
    }
    
    // Check for bullying using word boundaries
    const isBullying = bullyingWords.some(word => {
        const regex = new RegExp('\\b' + word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\b', 'i');
        return regex.test(text);
    });
    
    preview.style.display = 'block';
    
    // Check for negative using word boundaries
    const isNegative = bullyingWords.some(word => {
        const regex = new RegExp('\\b' + word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\b', 'i');
        return regex.test(text);
    });
    
    if (isNegative) {
        preview.innerHTML = '🔴 NEGATIVE DETECTED! 🔴<br><small>This will decrease your reputation</small>';
        preview.style.background = 'linear-gradient(45deg, #ff4757, #ff3838)';
        preview.style.color = 'white';
        preview.style.boxShadow = '0 0 20px rgba(255, 71, 87, 0.6)';
        preview.style.animation = 'negativeAlert 0.8s infinite alternate';
        
        // Shake the input
        input.style.animation = 'shake 0.5s ease-in-out';
        setTimeout(() => input.style.animation = '', 500);
        
    } else {
        preview.innerHTML = 'Comment looks clean<br><small>No reputation change</small>';
        preview.style.background = 'linear-gradient(45deg, #f8f9fa, #e9ecef)';
        preview.style.color = '#495057';
        preview.style.boxShadow = '0 0 10px rgba(0, 0, 0, 0.1)';
        preview.style.animation = 'none';
    }
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes negativeAlert {
        0% { transform: scale(1); }
        100% { transform: scale(1.05); }
    }
    
    @keyframes positiveGlow {
        0% { transform: scale(1); box-shadow: 0 0 20px rgba(46, 213, 115, 0.6); }
        100% { transform: scale(1.02); box-shadow: 0 0 30px rgba(46, 213, 115, 0.8); }
    }
    
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        25% { transform: translateX(-5px); }
        75% { transform: translateX(5px); }
    }
    
    @keyframes pulseGlow {
        0% { opacity: 0.8; }
        100% { opacity: 1; }
    }
`;
document.head.appendChild(style);

async function handleCommentSubmit(event) {
    event.preventDefault();
    
    const form = event.target;
    const postId = form.dataset.postId;
    const commentInput = form.querySelector('.comment-input');
    const content = commentInput.value.trim();
    const submitButton = form.querySelector('.comment-submit');
    
    if (!content) return;
    
    // Show loading state
    submitButton.textContent = 'Analyzing...';
    submitButton.disabled = true;
    
    try {
        const response = await fetch('/add_comment', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                post_id: postId,
                content: content
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Add comment to DOM with animation
            addCommentToDOM(form, data.comment);
            
            // Update reputation score with animation if provided (only for cyberbullying)
            if (data.reputation_changed && data.new_reputation !== undefined) {
                updateReputationScore(data.new_reputation, data.comment.toxicity_level);
            }
            
            // Show cyberbullying detection result
            showCyberbullyingResult(data.comment);
            
            // Clear input and preview
            commentInput.value = '';
            const preview = form.querySelector('.sentiment-preview');
            if (preview) preview.style.display = 'none';
            
        } else if (data.blocked) {
            // Handle blocked comment with dramatic animation
            showBlockedCommentAnimation(data);
            
            // Clear input but keep it disabled temporarily
            commentInput.value = '';
            commentInput.disabled = true;
            commentInput.placeholder = 'Commenting blocked - Reputation too low';
            
            setTimeout(() => {
                commentInput.disabled = false;
                commentInput.placeholder = 'Improve your reputation to comment...';
            }, 5000);
            
        } else {
            showAnimatedNotification('Error adding comment: ' + data.error, 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error adding comment', 'error');
    } finally {
        // Reset button
        submitButton.textContent = 'Post';
        submitButton.disabled = false;
    }
}

function addCommentToDOM(form, comment) {
    const commentsSection = form.closest('.comments-section');
    const commentsList = commentsSection.querySelector('.comments-list') || 
                        commentsSection.insertBefore(document.createElement('div'), form);
    commentsList.className = 'comments-list';
    
    const commentElement = document.createElement('div');
    commentElement.className = 'comment';
    commentElement.style.cssText = 'opacity: 0; transform: translateY(20px); transition: all 0.5s;';
    
    // Cyberbullying detection badge - only show for toxic content
    let toxicityBadge = '';
    if (comment.toxicity_level === 'intense') {
        toxicityBadge = '<span class="toxicity-badge intense">🚨 INTENSE</span>';
    } else if (comment.toxicity_level === 'medium') {
        toxicityBadge = '<span class="toxicity-badge medium">🔶 MEDIUM</span>';
    } else if (comment.toxicity_level === 'low') {
        toxicityBadge = '<span class="toxicity-badge low">🔸 LOW</span>';
    }
    // Clean comments show no badge - default clean appearance
    
    commentElement.innerHTML = `
        <span class="comment-author">${comment.author}</span>
        ${comment.content}
        ${toxicityBadge}
    `;
    
    commentsList.appendChild(commentElement);
    
    // Animate in
    setTimeout(() => {
        commentElement.style.opacity = '1';
        commentElement.style.transform = 'translateY(0)';
    }, 100);
}

function updateReputationScore(newScore, toxicityLevel) {
    const reputationElements = document.querySelectorAll('.reputation-score, .reputation-display');
    
    reputationElements.forEach(element => {
        // Add animation class
        element.style.transition = 'all 0.5s ease';
        
        if (toxicityLevel === 'intense') {
            element.style.backgroundColor = '#ffebee';
            element.style.color = '#d50000';
            element.style.transform = 'scale(1.15)';
            element.style.animation = 'intensePulse 1s ease-in-out 3';
        } else if (toxicityLevel === 'medium') {
            element.style.backgroundColor = '#fff3e0';
            element.style.color = '#f57c00';
            element.style.transform = 'scale(1.1)';
        } else if (toxicityLevel === 'low') {
            element.style.backgroundColor = '#fffde7';
            element.style.color = '#ff8f00';
            element.style.transform = 'scale(1.05)';
        }
        
        // Update text
        if (element.classList.contains('reputation-display')) {
            element.textContent = `Reputation: ${newScore}/50.0`;
        } else {
            element.textContent = `${newScore}/50`;
        }
        
        // Reset animation after delay
        setTimeout(() => {
            element.style.backgroundColor = '';
            element.style.color = '';
            element.style.transform = 'scale(1)';
        }, 2000);
    });
}

function showCyberbullyingResult(comment) {
    let message = '';
    let type = '';
    
    if (comment.is_cyberbullying) {
        if (comment.toxicity_level === 'intense') {
            message = `🚨 INTENSE CYBERBULLYING DETECTED! 🚨 Reputation decreased by 3.0 points!`;
            type = 'intense';
            
            // Intense warning effect
            document.body.style.animation = 'screenShake 0.8s ease-in-out';
            setTimeout(() => document.body.style.animation = '', 800);
            
        } else if (comment.toxicity_level === 'medium') {
            message = `🔶 MEDIUM CYBERBULLYING DETECTED! Reputation decreased by 2.0 points!`;
            type = 'medium';
            
            // Medium warning effect
            document.body.style.animation = 'negativeFlash 0.5s ease-in-out';
            setTimeout(() => document.body.style.animation = '', 500);
            
        } else if (comment.toxicity_level === 'low') {
            message = `🔸 LOW CYBERBULLYING DETECTED. Reputation decreased by 1.0 point.`;
            type = 'low';
        }
        
    } else {
        // Don't show notification for clean comments - they're the default
        return;
    }
    
    showAnimatedNotification(message, type);
}

function createCleanCommentEffect() {
    // Create subtle positive indicators
    for (let i = 0; i < 3; i++) {
        setTimeout(() => {
            const indicator = document.createElement('div');
            indicator.innerHTML = ['✅', '💚', '🌟'][Math.floor(Math.random() * 3)];
            indicator.style.cssText = `
                position: fixed;
                font-size: 20px;
                pointer-events: none;
                z-index: 9999;
                left: ${Math.random() * window.innerWidth}px;
                top: ${window.innerHeight}px;
                animation: floatUp 2s ease-out forwards;
                opacity: 0.7;
            `;
            document.body.appendChild(indicator);
            
            setTimeout(() => indicator.remove(), 2000);
        }, i * 200);
    }
}

// Add more CSS animations
const moreStyle = document.createElement('style');
moreStyle.textContent = `
    @keyframes negativeFlash {
        0%, 100% { background-color: transparent; }
        50% { background-color: rgba(255, 71, 87, 0.1); }
    }
    
    @keyframes floatUp {
        0% {
            transform: translateY(0) rotate(0deg);
            opacity: 1;
        }
        100% {
            transform: translateY(-200px) rotate(360deg);
            opacity: 0;
        }
    }
`;
document.head.appendChild(moreStyle);

function showAnimatedNotification(message, type = 'info') {
    // Create highly animated notification
    const notification = document.createElement('div');
    notification.innerHTML = message;
    
    if (type === 'bullying') {
        notification.style.cssText = `
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%) scale(0);
            padding: 20px 30px;
            border-radius: 15px;
            font-size: 18px;
            font-weight: bold;
            z-index: 9999;
            background: linear-gradient(45deg, #ff4757, #ff3838);
            color: white;
            text-align: center;
            box-shadow: 0 0 50px rgba(255, 71, 87, 0.8);
            animation: bullyingPopup 2s ease-out forwards;
            border: 3px solid #fff;
        `;
    } else {
        notification.style.cssText = `
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%) scale(0);
            padding: 20px 30px;
            border-radius: 15px;
            font-size: 18px;
            font-weight: bold;
            z-index: 9999;
            background: linear-gradient(45deg, #2ed573, #1dd1a1);
            color: white;
            text-align: center;
            box-shadow: 0 0 50px rgba(46, 213, 115, 0.8);
            animation: positivePopup 2s ease-out forwards;
            border: 3px solid #fff;
        `;
    }
    
    document.body.appendChild(notification);
    
    // Auto remove after animation
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 2000);
}

function showBlockedCommentAnimation(data) {
    // Create dramatic blocked overlay
    const overlay = document.createElement('div');
    overlay.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.8);
        z-index: 10000;
        display: flex;
        align-items: center;
        justify-content: center;
        animation: overlayFadeIn 0.3s ease-out;
    `;
    
    const blockedMessage = document.createElement('div');
    blockedMessage.innerHTML = `
        <div style="text-align: center;">
            <div style="font-size: 80px; margin-bottom: 20px; animation: blockShake 0.5s ease-in-out infinite;">🚫</div>
            <h2 style="color: #ff4757; font-size: 32px; margin-bottom: 15px; animation: textGlow 1s ease-in-out infinite alternate;">COMMENTING BLOCKED!</h2>
            <p style="color: white; font-size: 18px; margin-bottom: 10px;">Your reputation is too low: <span style="color: #ff4757; font-weight: bold;">${data.reputation.toFixed(1)}/50.0</span></p>
            <p style="color: white; font-size: 16px; margin-bottom: 20px;">Minimum required: <span style="color: #2ed573; font-weight: bold;">10.0/50.0</span></p>
            <p style="color: #ffa502; font-size: 14px; max-width: 400px; line-height: 1.5;">${data.message}</p>
            <button id="closeBlocked" style="
                margin-top: 30px;
                padding: 12px 30px;
                background: linear-gradient(45deg, #ff4757, #ff3838);
                color: white;
                border: none;
                border-radius: 25px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
                animation: buttonPulse 1s ease-in-out infinite;
            ">UNDERSTOOD</button>
        </div>
    `;
    
    overlay.appendChild(blockedMessage);
    document.body.appendChild(overlay);
    
    // Close button functionality
    document.getElementById('closeBlocked').addEventListener('click', () => {
        overlay.style.animation = 'overlayFadeOut 0.3s ease-out forwards';
        setTimeout(() => overlay.remove(), 300);
    });
    
    // Auto close after 8 seconds
    setTimeout(() => {
        if (overlay.parentNode) {
            overlay.style.animation = 'overlayFadeOut 0.3s ease-out forwards';
            setTimeout(() => overlay.remove(), 300);
        }
    }, 8000);
    
    // Screen shake effect
    document.body.style.animation = 'screenShake 0.5s ease-in-out';
    setTimeout(() => document.body.style.animation = '', 500);
}

// Add popup animations
const popupStyle = document.createElement('style');
popupStyle.textContent = `
    @keyframes bullyingPopup {
        0% {
            transform: translate(-50%, -50%) scale(0) rotate(-180deg);
            opacity: 0;
        }
        50% {
            transform: translate(-50%, -50%) scale(1.2) rotate(0deg);
            opacity: 1;
        }
        70% {
            transform: translate(-50%, -50%) scale(0.9) rotate(0deg);
        }
        100% {
            transform: translate(-50%, -50%) scale(0) rotate(180deg);
            opacity: 0;
        }
    }
    
    @keyframes positivePopup {
        0% {
            transform: translate(-50%, -50%) scale(0);
            opacity: 0;
        }
        30% {
            transform: translate(-50%, -50%) scale(1.3);
            opacity: 1;
        }
        60% {
            transform: translate(-50%, -50%) scale(1);
        }
        100% {
            transform: translate(-50%, -50%) scale(0);
            opacity: 0;
        }
    }
    
    @keyframes overlayFadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    @keyframes overlayFadeOut {
        from { opacity: 1; }
        to { opacity: 0; }
    }
    
    @keyframes blockShake {
        0%, 100% { transform: rotate(0deg); }
        25% { transform: rotate(-10deg); }
        75% { transform: rotate(10deg); }
    }
    
    @keyframes textGlow {
        0% { text-shadow: 0 0 10px #ff4757; }
        100% { text-shadow: 0 0 20px #ff4757, 0 0 30px #ff4757; }
    }
    
    @keyframes buttonPulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.05); }
    }
    
    @keyframes screenShake {
        0%, 100% { transform: translateX(0); }
        25% { transform: translateX(-10px); }
        75% { transform: translateX(10px); }
    }
`;
document.head.appendChild(popupStyle);

async function handlePostSubmit(event) {
    event.preventDefault();
    
    const form = event.target;
    const formData = new FormData(form);
    
    try {
        const response = await fetch('/create_post', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            window.location.href = '/feed';
        } else {
            const data = await response.json();
            alert('Error creating post: ' + (data.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error creating post');
    }
}

// Utility function to format timestamps
function formatTimestamp(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now - date;
    
    const minutes = Math.floor(diff / 60000);
    const hours = Math.floor(diff / 3600000);
    const days = Math.floor(diff / 86400000);
    
    if (minutes < 1) return 'just now';
    if (minutes < 60) return `${minutes}m`;
    if (hours < 24) return `${hours}h`;
    return `${days}d`;
}


// Handle Reply Button Clicks
document.addEventListener('DOMContentLoaded', function() {
    // Reply button click handlers
    const replyButtons = document.querySelectorAll('.reply-btn');
    replyButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const commentId = this.dataset.commentId;
            const replyForm = document.getElementById(`reply-form-${commentId}`);
            
            // Hide all other reply forms
            document.querySelectorAll('.reply-form-container').forEach(form => {
                if (form.id !== `reply-form-${commentId}`) {
                    form.style.display = 'none';
                }
            });
            
            // Toggle this reply form
            if (replyForm.style.display === 'none') {
                replyForm.style.display = 'block';
                replyForm.querySelector('.reply-input').focus();
            } else {
                replyForm.style.display = 'none';
            }
        });
    });
    
    // Cancel reply button handlers
    const cancelButtons = document.querySelectorAll('.cancel-reply-btn');
    cancelButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const commentId = this.dataset.commentId;
            const replyForm = document.getElementById(`reply-form-${commentId}`);
            replyForm.style.display = 'none';
            replyForm.querySelector('.reply-input').value = '';
        });
    });
    
    // Handle reply form submission
    const replyForms = document.querySelectorAll('.reply-form');
    replyForms.forEach(form => {
        form.addEventListener('submit', handleReplySubmit);
    });
});

async function handleReplySubmit(event) {
    event.preventDefault();
    
    const form = event.target;
    const postId = form.dataset.postId;
    const parentId = form.dataset.parentId;
    const input = form.querySelector('.reply-input');
    const content = input.value.trim();
    const submitButton = form.querySelector('button[type="submit"]');
    
    if (!content) return;
    
    // Show loading state
    const originalButtonText = submitButton.textContent;
    submitButton.textContent = 'Posting...';
    submitButton.disabled = true;
    
    try {
        const response = await fetch('/add_comment', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                post_id: parseInt(postId),
                parent_id: parseInt(parentId),  // Include parent_id for nested comment
                content: content
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Add reply to DOM dynamically without page reload
            addReplyToDOM(parentId, data.comment);
            
            // Clear input and hide form
            input.value = '';
            form.closest('.reply-form-container').style.display = 'none';
            
            // Show success notification
            showNotification('Reply posted successfully!', 'success');
            
            // Update reputation if changed
            if (data.reputation_changed && data.new_reputation !== undefined) {
                updateReputationScore(data.new_reputation, data.comment.toxicity_level);
            }
            
            // Show toxicity result if applicable
            if (data.comment.is_cyberbullying) {
                showCyberbullyingResult(data.comment);
            }
        } else if (data.blocked) {
            // Handle blocked reply with animation
            showBlockedCommentAnimation(data);
            input.value = '';
        } else {
            // Handle other errors
            showNotification(data.error || 'Failed to post reply', 'error');
        }
    } catch (error) {
        console.error('Error posting reply:', error);
        showNotification('Error posting reply. Please try again.', 'error');
    } finally {
        // Reset button
        submitButton.textContent = originalButtonText;
        submitButton.disabled = false;
    }
}

function showNotification(message, type) {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 16px 24px;
        background: ${type === 'success' ? '#10b981' : '#ef4444'};
        color: white;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 10000;
        animation: slideIn 0.3s ease-out;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Add slide animations
const notificationStyle = document.createElement('style');
notificationStyle.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(notificationStyle);

// Collapse/Expand Reply Threads
const collapsedStates = {}; // Store collapsed state in memory

function toggleReplies(commentId) {
    const repliesContainer = document.getElementById(`replies-${commentId}`);
    const toggleButton = document.querySelector(`.collapse-toggle[data-comment-id="${commentId}"]`);
    
    if (!repliesContainer || !toggleButton) return;
    
    const toggleIcon = toggleButton.querySelector('.toggle-icon');
    const toggleText = toggleButton.querySelector('.toggle-text');
    
    // Toggle visibility
    if (repliesContainer.style.display === 'none') {
        // Expand
        repliesContainer.style.display = 'block';
        toggleIcon.textContent = '▼';
        toggleText.textContent = 'Hide replies';
        collapsedStates[commentId] = false;
    } else {
        // Collapse
        repliesContainer.style.display = 'none';
        toggleIcon.textContent = '▶';
        toggleText.textContent = 'Show replies';
        collapsedStates[commentId] = true;
    }
}

// Initialize collapse/expand toggle buttons
document.addEventListener('DOMContentLoaded', function() {
    const collapseToggles = document.querySelectorAll('.collapse-toggle');
    collapseToggles.forEach(toggle => {
        toggle.addEventListener('click', function() {
            const commentId = this.dataset.commentId;
            toggleReplies(commentId);
        });
    });
});

// Update reply count display
function updateReplyCount(commentId, delta) {
    const replyCountElement = document.getElementById(`reply-count-${commentId}`);
    
    if (!replyCountElement) {
        // Create reply count element if it doesn't exist
        if (delta > 0) {
            const replyButtonContainer = document.querySelector(`.reply-btn[data-comment-id="${commentId}"]`)?.parentElement;
            if (replyButtonContainer) {
                const newReplyCount = document.createElement('span');
                newReplyCount.className = 'reply-count';
                newReplyCount.id = `reply-count-${commentId}`;
                newReplyCount.style.cssText = 'font-size: 12px; color: #8e8e8e;';
                newReplyCount.textContent = '1 reply';
                replyButtonContainer.appendChild(newReplyCount);
                
                // Also add collapse/expand button
                const collapseButton = document.createElement('button');
                collapseButton.className = 'collapse-toggle';
                collapseButton.dataset.commentId = commentId;
                collapseButton.style.cssText = 'background: none; border: none; color: #8e8e8e; font-size: 12px; cursor: pointer; padding: 4px 8px;';
                collapseButton.innerHTML = '<span class="toggle-icon">▼</span> <span class="toggle-text">Hide replies</span>';
                collapseButton.addEventListener('click', function() {
                    toggleReplies(commentId);
                });
                replyButtonContainer.appendChild(collapseButton);
            }
        }
        return;
    }
    
    // Parse current count
    const currentText = replyCountElement.textContent;
    const currentCount = parseInt(currentText.match(/\d+/)[0]);
    const newCount = currentCount + delta;
    
    if (newCount <= 0) {
        // Remove reply count element
        replyCountElement.remove();
        // Also remove collapse toggle
        const collapseToggle = document.querySelector(`.collapse-toggle[data-comment-id="${commentId}"]`);
        if (collapseToggle) collapseToggle.remove();
    } else {
        // Update count text
        replyCountElement.textContent = `${newCount} ${newCount === 1 ? 'reply' : 'replies'}`;
    }
}

// Add reply to DOM dynamically
function addReplyToDOM(parentCommentId, replyData) {
    let repliesContainer = document.getElementById(`replies-${parentCommentId}`);
    
    // Create replies container if it doesn't exist
    if (!repliesContainer) {
        const parentComment = document.querySelector(`.comment [data-comment-id="${parentCommentId}"]`)?.closest('.comment');
        if (!parentComment) return;
        
        repliesContainer = document.createElement('div');
        repliesContainer.className = 'replies-container';
        repliesContainer.id = `replies-${parentCommentId}`;
        repliesContainer.style.cssText = 'margin-left: 32px; margin-top: 12px; border-left: 2px solid #dbdbdb; padding-left: 12px;';
        
        // Insert before the comment form if it exists, otherwise append
        const replyForm = parentComment.querySelector(`#reply-form-${parentCommentId}`);
        if (replyForm) {
            replyForm.parentNode.insertBefore(repliesContainer, replyForm);
        } else {
            parentComment.appendChild(repliesContainer);
        }
    }
    
    // Create reply element
    const replyElement = document.createElement('div');
    replyElement.className = 'reply-comment';
    replyElement.style.cssText = 'margin-bottom: 12px; padding: 8px; background: #ffffff; border-radius: 6px; opacity: 0; transform: translateY(20px); transition: all 0.5s;';
    
    // Build toxicity badge HTML
    let toxicityBadge = '';
    if (replyData.toxicity_level === 'intense') {
        toxicityBadge = '<span class="toxicity-badge intense" style="font-size: 10px; padding: 2px 6px;">🚨 INTENSE</span>';
    } else if (replyData.toxicity_level === 'medium') {
        toxicityBadge = '<span class="toxicity-badge medium" style="font-size: 10px; padding: 2px 6px;">🔶 MEDIUM</span>';
    } else if (replyData.toxicity_level === 'low') {
        toxicityBadge = '<span class="toxicity-badge low" style="font-size: 10px; padding: 2px 6px;">🔸 LOW</span>';
    }
    
    // Get current user info (if available from page context)
    const isOwnReply = true; // Assume it's the current user's reply since they just posted it
    
    replyElement.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 6px;">
            <div>
                <a href="/profile/${replyData.author}" style="text-decoration: none; font-weight: 600; font-size: 13px;">
                    ${replyData.author}
                </a>
                <span style="font-size: 11px; color: #8e8e8e; margin-left: 6px;">
                    just now
                </span>
            </div>
            <div style="display: flex; align-items: center; gap: 6px;">
                ${toxicityBadge}
            </div>
        </div>
        <div style="font-size: 13px; margin-bottom: 6px;">
            ${replyData.content}
        </div>
    `;
    
    repliesContainer.appendChild(replyElement);
    
    // Animate in
    setTimeout(() => {
        replyElement.style.opacity = '1';
        replyElement.style.transform = 'translateY(0)';
    }, 100);
    
    // Update reply count
    updateReplyCount(parentCommentId, 1);
}
