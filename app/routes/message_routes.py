from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.models import Message, User
from datetime import datetime
from bson import ObjectId

messages_bp = Blueprint('messages', __name__)


@messages_bp.route('/')
@messages_bp.route('/inbox')
@login_required
def inbox():
    sent_messages = Message.objects(sender=current_user)
    received_messages = Message.objects(recipient=current_user)
    
    conversations = {}
    
    for msg in received_messages:
        partner_id = str(msg.sender.id)
        if partner_id not in conversations:
            conversations[partner_id] = {
                'user': msg.sender,
                'last_message': msg,
                'unread_count': 0
            }
        else:
            if msg.created_at > conversations[partner_id]['last_message'].created_at:
                conversations[partner_id]['last_message'] = msg
        
        if not msg.is_read:
            conversations[partner_id]['unread_count'] += 1
    
    for msg in sent_messages:
        partner_id = str(msg.recipient.id)
        if partner_id not in conversations:
            conversations[partner_id] = {
                'user': msg.recipient,
                'last_message': msg,
                'unread_count': 0
            }
        else:
            if msg.created_at > conversations[partner_id]['last_message'].created_at:
                conversations[partner_id]['last_message'] = msg
    
    conversation_list = sorted(
        conversations.values(),
        key=lambda x: x['last_message'].created_at,
        reverse=True
    )
    
    return render_template(
        'messages/inbox.html',
        conversations=conversation_list,
        active_page='inbox'
    )


@messages_bp.route('/conversation/<user_id>')
@login_required
def conversation(user_id):
    try:
        other_user = User.objects(id=user_id).first()
        if not other_user:
            flash('User not found.', 'danger')
            return redirect(url_for('messages.inbox'))
        
        messages_sent = Message.objects(sender=current_user, recipient=other_user)
        messages_received = Message.objects(sender=other_user, recipient=current_user)
        
        all_messages = list(messages_sent) + list(messages_received)
        all_messages.sort(key=lambda x: x.created_at)
        
        for msg in messages_received:
            if not msg.is_read:
                msg.is_read = True
                msg.read_at = datetime.utcnow()
                msg.save()
        
        sent_all = Message.objects(sender=current_user)
        received_all = Message.objects(recipient=current_user)
        
        conversations = {}
        
        for msg in received_all:
            partner_id = str(msg.sender.id)
            if partner_id not in conversations:
                conversations[partner_id] = {
                    'user': msg.sender,
                    'last_message': msg,
                    'unread_count': 0
                }
            else:
                if msg.created_at > conversations[partner_id]['last_message'].created_at:
                    conversations[partner_id]['last_message'] = msg
            
            if not msg.is_read and msg.sender.id != other_user.id:
                conversations[partner_id]['unread_count'] += 1
        
        for msg in sent_all:
            partner_id = str(msg.recipient.id)
            if partner_id not in conversations:
                conversations[partner_id] = {
                    'user': msg.recipient,
                    'last_message': msg,
                    'unread_count': 0
                }
            else:
                if msg.created_at > conversations[partner_id]['last_message'].created_at:
                    conversations[partner_id]['last_message'] = msg
        
        conversation_list = sorted(
            conversations.values(),
            key=lambda x: x['last_message'].created_at,
            reverse=True
        )
        
        return render_template(
            'messages/inbox.html',
            conversations=conversation_list,
            active_conversation=other_user,
            messages=all_messages,
            active_page='inbox'
        )
    except Exception as e:
        flash('Error loading conversation.', 'danger')
        return redirect(url_for('messages.inbox'))


@messages_bp.route('/compose')
@login_required
def compose():
    recipient_id = request.args.get('to')
    
    if recipient_id:
        return redirect(url_for('messages.conversation', user_id=recipient_id))
    
    all_users = User.objects(id__ne=current_user.id, role__ne='admin').order_by('full_name')
    
    return render_template(
        'messages/compose.html',
        all_users=all_users,
        active_page='compose'
    )


@messages_bp.route('/send', methods=['POST'])
@login_required
def send():
    recipient_id = request.form.get('recipient_id')
    subject = request.form.get('subject', '').strip()
    content = request.form.get('content', '').strip()
    
    if not recipient_id:
        flash('Please select a recipient.', 'danger')
        return redirect(url_for('messages.compose'))
    
    if not content:
        flash('Message content cannot be empty.', 'danger')
        return redirect(url_for('messages.compose', to=recipient_id))
    
    if len(content) > 5000:
        flash('Message is too long. Maximum 5000 characters.', 'danger')
        return redirect(url_for('messages.compose', to=recipient_id))
    
    try:
        recipient = User.objects(id=recipient_id).first()
        if not recipient:
            flash('Recipient not found.', 'danger')
            return redirect(url_for('messages.compose'))
    except:
        flash('Invalid recipient.', 'danger')
        return redirect(url_for('messages.compose'))
    
    try:
        message = Message(
            sender=current_user,
            recipient=recipient,
            subject=subject if subject else None,
            content=content,
            is_read=False,
            created_at=datetime.utcnow()
        )
        message.save()
        
        flash(f'Message sent to {recipient.full_name}!', 'success')
        return redirect(url_for('messages.conversation', user_id=str(recipient.id)))
    except Exception as e:
        flash('Failed to send message. Please try again.', 'danger')
        return redirect(url_for('messages.compose', to=recipient_id))


@messages_bp.route('/view/<message_id>')
@login_required
def view(message_id):
    try:
        message = Message.objects(id=message_id).first()
        
        if not message:
            flash('Message not found.', 'danger')
            return redirect(url_for('messages.inbox'))
        
        if message.sender.id != current_user.id and message.recipient.id != current_user.id:
            flash('You do not have permission to view this message.', 'danger')
            return redirect(url_for('messages.inbox'))
        
        if message.recipient.id == current_user.id and not message.is_read:
            message.is_read = True
            message.read_at = datetime.utcnow()
            message.save()
        
        return render_template('messages/view.html', message=message)
    
    except Exception as e:
        flash('Error viewing message.', 'danger')
        return redirect(url_for('messages.inbox'))


@messages_bp.route('/delete/<message_id>', methods=['POST'])
@login_required
def delete(message_id):
    try:
        message = Message.objects(id=message_id).first()
        
        if not message:
            flash('Message not found.', 'danger')
            return redirect(url_for('messages.inbox'))
        
        if message.sender.id != current_user.id and message.recipient.id != current_user.id:
            flash('You do not have permission to delete this message.', 'danger')
            return redirect(url_for('messages.inbox'))
        
        message.delete()
        flash('Message deleted successfully.', 'success')
        
        if request.referrer and 'sent' in request.referrer:
            return redirect(url_for('messages.sent'))
        else:
            return redirect(url_for('messages.inbox'))
    
    except Exception as e:
        flash('Error deleting message.', 'danger')
        return redirect(url_for('messages.inbox'))


@messages_bp.route('/unread-count')
@login_required
def unread_count():
    count = Message.objects(recipient=current_user, is_read=False).count()
    return jsonify({'count': count})
